from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite
from numbers import Real
from typing import Literal

import numpy as np
import pandas as pd

from portfolio_risk.performance import (
    MonthlyVolatilityResult,
    calculate_monthly_volatility,
)


@dataclass(frozen=True)
class VaREstimate:
    confidence_level: float
    return_quantile: float
    loss_fraction: float
    loss_amount: float


@dataclass(frozen=True)
class VaRResult:
    method: Literal["historical", "monte_carlo_lognormal"]
    start_date: pd.Timestamp
    end_date: pd.Timestamp
    monthly_return_count: int
    portfolio_value: float
    estimates: tuple[VaREstimate, ...]
    scenario_count: int | None = None
    random_seed: int | None = None
    log_return_mean: float | None = None
    log_return_sample_std: float | None = None


def _validate_confidence_levels(confidence_levels: Sequence[float]) -> tuple[float, ...]:
    if isinstance(confidence_levels, (str, bytes)):
        raise ValueError(
            "confidence_levels must be a non-empty sequence of unique values in (0, 1)"
        )
    try:
        levels = tuple(confidence_levels)
    except TypeError as error:
        raise ValueError(
            "confidence_levels must be a non-empty sequence of unique values in (0, 1)"
        ) from error

    if not levels:
        raise ValueError(
            "confidence_levels must be a non-empty sequence of unique values in (0, 1)"
        )

    normalized: list[float] = []
    for level in levels:
        if isinstance(level, bool) or not isinstance(level, Real):
            raise ValueError("confidence levels must be finite numbers in (0, 1)")
        numeric_level = float(level)
        if not isfinite(numeric_level) or not 0 < numeric_level < 1:
            raise ValueError("confidence levels must be finite numbers in (0, 1)")
        normalized.append(numeric_level)

    if len(set(normalized)) != len(normalized):
        raise ValueError("confidence_levels must contain unique values")
    return tuple(normalized)


def _make_result(
    *,
    method: Literal["historical", "monte_carlo_lognormal"],
    monthly: MonthlyVolatilityResult,
    portfolio_value: float,
    confidence_levels: tuple[float, ...],
    return_quantiles: Sequence[float],
    scenario_count: int | None = None,
    random_seed: int | None = None,
    log_return_mean: float | None = None,
    log_return_sample_std: float | None = None,
) -> VaRResult:
    estimates = []
    for confidence_level, return_quantile in zip(
        confidence_levels, return_quantiles, strict=True
    ):
        quantile = float(return_quantile)
        loss_fraction = max(0.0, -quantile)
        loss_amount = loss_fraction * portfolio_value
        if not isfinite(loss_fraction) or not isfinite(loss_amount):
            raise ValueError("VaR estimate is outside the supported numeric range")
        estimates.append(
            VaREstimate(
                confidence_level=confidence_level,
                return_quantile=quantile,
                loss_fraction=loss_fraction,
                loss_amount=loss_amount,
            )
        )

    return VaRResult(
        method=method,
        start_date=monthly.start_date,
        end_date=monthly.end_date,
        monthly_return_count=monthly.monthly_return_count,
        portfolio_value=portfolio_value,
        estimates=tuple(estimates),
        scenario_count=scenario_count,
        random_seed=random_seed,
        log_return_mean=log_return_mean,
        log_return_sample_std=log_return_sample_std,
    )


def _monthly_inputs(
    portfolio: pd.DataFrame,
    confidence_levels: Sequence[float],
) -> tuple[MonthlyVolatilityResult, float, np.ndarray, tuple[float, ...]]:
    levels = _validate_confidence_levels(confidence_levels)
    monthly = calculate_monthly_volatility(portfolio)
    monthly_returns = monthly.monthly_returns.to_numpy(dtype=float)
    portfolio_value = float(portfolio["portfolio_value"].iloc[-1])
    return monthly, portfolio_value, monthly_returns, levels


def calculate_historical_var(
    portfolio: pd.DataFrame,
    *,
    confidence_levels: Sequence[float] = (0.95, 0.99),
) -> VaRResult:
    """Estimate one-month historical VaR from fully covered calendar-month returns."""
    monthly, portfolio_value, returns, levels = _monthly_inputs(
        portfolio, confidence_levels
    )
    return_quantiles = [
        float(np.quantile(returns, 1.0 - confidence, method="linear"))
        for confidence in levels
    ]
    return _make_result(
        method="historical",
        monthly=monthly,
        portfolio_value=portfolio_value,
        confidence_levels=levels,
        return_quantiles=return_quantiles,
    )


def calculate_monte_carlo_var(
    portfolio: pd.DataFrame,
    *,
    confidence_levels: Sequence[float] = (0.95, 0.99),
    scenario_count: int = 100_000,
    random_seed: int = 42,
) -> VaRResult:
    """Estimate one-month VaR using seeded Monte Carlo lognormal return scenarios."""
    if isinstance(scenario_count, bool) or not isinstance(
        scenario_count, (int, np.integer)
    ):
        raise ValueError("scenario_count must be a positive integer")
    if scenario_count < 1:
        raise ValueError("scenario_count must be a positive integer")
    if isinstance(random_seed, bool) or not isinstance(random_seed, (int, np.integer)):
        raise ValueError("random_seed must be a non-negative integer")
    if random_seed < 0:
        raise ValueError("random_seed must be a non-negative integer")

    monthly, portfolio_value, returns, levels = _monthly_inputs(
        portfolio, confidence_levels
    )
    with np.errstate(over="ignore", invalid="ignore"):
        log_returns = np.log1p(returns)
    if not np.isfinite(log_returns).all():
        raise ValueError("Monthly log returns are outside the supported numeric range")

    log_return_mean = float(log_returns.mean())
    log_return_sample_std = float(log_returns.std(ddof=1))
    if not isfinite(log_return_mean) or not isfinite(log_return_sample_std):
        raise ValueError("Monthly log-return parameters are outside the supported numeric range")

    generator = np.random.default_rng(int(random_seed))
    simulated_log_returns = generator.normal(
        loc=log_return_mean,
        scale=log_return_sample_std,
        size=int(scenario_count),
    )
    with np.errstate(over="ignore", invalid="ignore"):
        simulated_returns = np.expm1(simulated_log_returns)
    if not np.isfinite(simulated_returns).all():
        raise ValueError("Simulated returns are outside the supported numeric range")

    return_quantiles = [
        float(np.quantile(simulated_returns, 1.0 - confidence, method="linear"))
        for confidence in levels
    ]
    return _make_result(
        method="monte_carlo_lognormal",
        monthly=monthly,
        portfolio_value=portfolio_value,
        confidence_levels=levels,
        return_quantiles=return_quantiles,
        scenario_count=int(scenario_count),
        random_seed=int(random_seed),
        log_return_mean=log_return_mean,
        log_return_sample_std=log_return_sample_std,
    )
