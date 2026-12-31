from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from math import isfinite
from numbers import Real
from typing import Literal

import pandas as pd

from portfolio_risk.performance import calculate_performance
from portfolio_risk.portfolio_returns import ASSET_SYMBOLS, TARGET_WEIGHTS

AssetClass = Literal["equity", "fixed_income"]

_ASSET_CLASSES: Mapping[str, AssetClass] = {
    "XEQT.TO": "equity",
    "ZAG.TO": "fixed_income",
}


@dataclass(frozen=True)
class AssetExposure:
    symbol: str
    asset_class: AssetClass
    weight: float
    amount: float


@dataclass(frozen=True)
class ExposureSummary:
    as_of_date: pd.Timestamp
    portfolio_value: float
    currency: Literal["CAD"]
    asset_exposures: tuple[AssetExposure, ...]
    sector_exposure_available: bool
    underlying_currency_exposure_available: bool
    interest_rate_sensitivity_available: bool


@dataclass(frozen=True)
class AssetStressImpact:
    symbol: str
    weight: float
    simple_return_shock: float
    portfolio_return_contribution: float
    pnl_amount: float


@dataclass(frozen=True)
class StressScenarioResult:
    scenario_name: str
    as_of_date: pd.Timestamp
    portfolio_value: float
    asset_impacts: tuple[AssetStressImpact, ...]
    portfolio_return: float
    loss_fraction: float
    loss_amount: float
    stressed_value: float


def _portfolio_snapshot(portfolio: pd.DataFrame) -> tuple[pd.Timestamp, float]:
    performance = calculate_performance(portfolio)
    portfolio_value = float(portfolio["portfolio_value"].iloc[-1])
    if not isfinite(portfolio_value):
        raise ValueError("Portfolio value must be finite")
    return performance.end_date, portfolio_value


def calculate_exposure_summary(portfolio: pd.DataFrame) -> ExposureSummary:
    """Summarize approved asset-class weights without implying ETF look-through data."""
    as_of_date, portfolio_value = _portfolio_snapshot(portfolio)
    exposures = tuple(
        AssetExposure(
            symbol=symbol,
            asset_class=_ASSET_CLASSES[symbol],
            weight=TARGET_WEIGHTS[symbol],
            amount=portfolio_value * TARGET_WEIGHTS[symbol],
        )
        for symbol in ASSET_SYMBOLS
    )
    if not all(isfinite(exposure.amount) for exposure in exposures):
        raise ValueError("Portfolio exposures are outside the supported numeric range")

    return ExposureSummary(
        as_of_date=as_of_date,
        portfolio_value=portfolio_value,
        currency="CAD",
        asset_exposures=exposures,
        sector_exposure_available=False,
        underlying_currency_exposure_available=False,
        interest_rate_sensitivity_available=False,
    )


def calculate_stress_scenario(
    portfolio: pd.DataFrame,
    *,
    scenario_name: str,
    asset_shocks: Mapping[str, float],
) -> StressScenarioResult:
    """Apply one-period direct simple-return shocks to the reference asset weights."""
    if not isinstance(scenario_name, str) or not scenario_name.strip():
        raise ValueError("scenario_name must be a non-empty string")
    if not isinstance(asset_shocks, Mapping) or set(asset_shocks) != set(ASSET_SYMBOLS):
        raise ValueError(
            f"asset_shocks must contain exactly: {', '.join(ASSET_SYMBOLS)}"
        )

    normalized_shocks: dict[str, float] = {}
    for symbol in ASSET_SYMBOLS:
        shock = asset_shocks[symbol]
        if isinstance(shock, bool) or not isinstance(shock, Real):
            raise ValueError(f"Shock for {symbol} must be a finite simple return")
        numeric_shock = float(shock)
        if not isfinite(numeric_shock) or numeric_shock < -1:
            raise ValueError(
                f"Shock for {symbol} must be finite and greater than or equal to -1"
            )
        normalized_shocks[symbol] = numeric_shock

    as_of_date, portfolio_value = _portfolio_snapshot(portfolio)
    impacts = []
    for symbol in ASSET_SYMBOLS:
        weight = TARGET_WEIGHTS[symbol]
        contribution = weight * normalized_shocks[symbol]
        pnl_amount = portfolio_value * contribution
        if not isfinite(contribution) or not isfinite(pnl_amount):
            raise ValueError("Stress result is outside the supported numeric range")
        impacts.append(
            AssetStressImpact(
                symbol=symbol,
                weight=weight,
                simple_return_shock=normalized_shocks[symbol],
                portfolio_return_contribution=contribution,
                pnl_amount=pnl_amount,
            )
        )

    portfolio_return = sum(impact.portfolio_return_contribution for impact in impacts)
    stressed_value = portfolio_value * (1.0 + portfolio_return)
    loss_fraction = max(0.0, -portfolio_return)
    loss_amount = loss_fraction * portfolio_value
    if (
        not isfinite(portfolio_return)
        or not isfinite(stressed_value)
        or not isfinite(loss_amount)
        or stressed_value < 0
    ):
        raise ValueError("Stress result is outside the supported numeric range")

    return StressScenarioResult(
        scenario_name=scenario_name.strip(),
        as_of_date=as_of_date,
        portfolio_value=portfolio_value,
        asset_impacts=tuple(impacts),
        portfolio_return=portfolio_return,
        loss_fraction=loss_fraction,
        loss_amount=loss_amount,
        stressed_value=stressed_value,
    )
