from __future__ import annotations

from collections.abc import Mapping
from math import isclose, isfinite
from types import MappingProxyType

import numpy as np
import pandas as pd

from portfolio_risk.asset_returns import ASSET_SYMBOLS

TARGET_WEIGHTS: Mapping[str, float] = MappingProxyType(
    {"XEQT.TO": 0.60, "ZAG.TO": 0.40}
)
INITIAL_PORTFOLIO_VALUE = 100_000.0
REQUIRED_COLUMNS = {
    "date",
    "symbol",
    "interval_start_date",
    "interval_end_date",
    "elapsed_calendar_days",
    "asset_return",
}
OUTPUT_COLUMNS = [
    "date",
    "interval_start_date",
    "interval_end_date",
    "elapsed_calendar_days",
    "xeqt_return",
    "zag_return",
    "portfolio_return",
    "portfolio_value",
]


def _validate_weights(target_weights: Mapping[str, float] | None) -> dict[str, float]:
    weights = TARGET_WEIGHTS if target_weights is None else target_weights
    if not isinstance(weights, Mapping) or set(weights) != set(ASSET_SYMBOLS):
        raise ValueError(f"Target weights must contain exactly: {', '.join(ASSET_SYMBOLS)}")

    normalized: dict[str, float] = {}
    for symbol in ASSET_SYMBOLS:
        value = weights[symbol]
        if isinstance(value, bool):
            raise ValueError(f"Target weight for {symbol} must be a finite number")
        try:
            numeric_value = float(value)
        except (OverflowError, TypeError, ValueError) as error:
            raise ValueError(f"Target weight for {symbol} must be a finite number") from error
        if not isfinite(numeric_value) or numeric_value < 0:
            raise ValueError(f"Target weight for {symbol} must be finite and non-negative")
        normalized[symbol] = numeric_value

    if not isclose(sum(normalized.values()), 1.0, rel_tol=0.0, abs_tol=1e-8):
        raise ValueError("Target weights must sum to 1.0")
    return normalized


def _require_utc_dates(values: pd.Series, column: str) -> None:
    if not isinstance(values.dtype, pd.DatetimeTZDtype) or str(values.dt.tz) != "UTC":
        raise ValueError(f"{column} must contain UTC-aware timestamps")


def build_portfolio_returns(
    aligned_asset_returns: pd.DataFrame,
    *,
    target_weights: Mapping[str, float] | None = None,
    initial_value: float = INITIAL_PORTFOLIO_VALUE,
) -> pd.DataFrame:
    """Calculate daily rebalanced portfolio returns and values from aligned asset returns."""
    missing_columns = REQUIRED_COLUMNS - set(aligned_asset_returns.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing_columns))}")

    weights = _validate_weights(target_weights)
    if isinstance(initial_value, bool):
        raise ValueError("The initial portfolio value must be finite and greater than zero")
    try:
        initial_value = float(initial_value)
    except (OverflowError, TypeError, ValueError) as error:
        raise ValueError(
            "The initial portfolio value must be finite and greater than zero"
        ) from error
    if not isfinite(initial_value) or initial_value <= 0:
        raise ValueError("The initial portfolio value must be finite and greater than zero")

    data = aligned_asset_returns.loc[:, sorted(REQUIRED_COLUMNS)].copy()
    _require_utc_dates(data["date"], "date")
    _require_utc_dates(data["interval_end_date"], "interval_end_date")
    _require_utc_dates(data["interval_start_date"], "interval_start_date")

    if data["date"].isna().any() or data["interval_end_date"].isna().any():
        raise ValueError("Valuation dates cannot be missing")
    if not data["date"].eq(data["interval_end_date"]).all():
        raise ValueError("Each date must match its interval end date")
    if data["symbol"].isna().any() or not data["symbol"].isin(ASSET_SYMBOLS).all():
        raise ValueError(f"Rows must contain only the selected assets: {', '.join(ASSET_SYMBOLS)}")
    if data.duplicated(["interval_end_date", "symbol"]).any():
        raise ValueError("Each asset must have exactly one row per interval end date")

    valuation_dates = pd.DatetimeIndex(data["interval_end_date"].drop_duplicates())
    if len(valuation_dates) == 0:
        raise ValueError("At least one valuation date is required")
    if not valuation_dates.is_monotonic_increasing:
        raise ValueError("Valuation dates must be in chronological order")

    try:
        data["asset_return"] = pd.to_numeric(data["asset_return"], errors="raise")
        data["elapsed_calendar_days"] = pd.to_numeric(
            data["elapsed_calendar_days"], errors="raise"
        )
    except (TypeError, ValueError) as error:
        raise ValueError("Asset returns and elapsed calendar days must be numeric") from error

    for index, end_date in enumerate(valuation_dates):
        interval = data.loc[data["interval_end_date"].eq(end_date)]
        if len(interval) != len(ASSET_SYMBOLS) or set(interval["symbol"]) != set(ASSET_SYMBOLS):
            raise ValueError(
                f"Each valuation date must contain exactly one row per selected asset: "
                f"{end_date.date().isoformat()}"
            )

        if index == 0:
            if interval["interval_start_date"].notna().any():
                raise ValueError("The first valuation must not have an interval start date")
            if interval["elapsed_calendar_days"].notna().any():
                raise ValueError("The first valuation must not have elapsed interval days")
            if interval["asset_return"].notna().any():
                raise ValueError("The first valuation must not have asset returns")
            continue

        start_date = valuation_dates[index - 1]
        elapsed_days = (end_date - start_date).days
        if not interval["interval_start_date"].eq(start_date).all():
            raise ValueError(
                f"Asset intervals must start at the preceding valuation: "
                f"{end_date.date().isoformat()}"
            )
        if not interval["elapsed_calendar_days"].eq(elapsed_days).all():
            raise ValueError(
                f"Elapsed calendar days do not match the interval ending "
                f"{end_date.date().isoformat()}"
            )

        returns = interval["asset_return"].to_numpy(dtype=float)
        if not np.isfinite(returns).all() or (returns <= -1).any():
            raise ValueError(
                f"Asset returns must be finite and greater than -1 for "
                f"{end_date.date().isoformat()}"
            )

    pivoted_returns = data.pivot(
        index="interval_end_date", columns="symbol", values="asset_return"
    ).reindex(columns=ASSET_SYMBOLS)
    portfolio_returns = sum(
        pivoted_returns[symbol] * weights[symbol] for symbol in ASSET_SYMBOLS
    )

    portfolio_values = [initial_value]
    for portfolio_return in portfolio_returns.iloc[1:]:
        next_value = portfolio_values[-1] * (1 + portfolio_return)
        if not isfinite(next_value):
            raise ValueError("The simulated portfolio value became non-finite")
        portfolio_values.append(next_value)

    intervals = (
        data.sort_values(["interval_end_date", "symbol"], kind="mergesort")
        .drop_duplicates("interval_end_date")
        .set_index("interval_end_date")
    )
    result = pd.DataFrame(
        {
            "date": intervals.index,
            "interval_start_date": intervals["interval_start_date"].to_numpy(),
            "interval_end_date": intervals.index,
            "elapsed_calendar_days": intervals["elapsed_calendar_days"].to_numpy(),
            "xeqt_return": pivoted_returns["XEQT.TO"].to_numpy(),
            "zag_return": pivoted_returns["ZAG.TO"].to_numpy(),
            "portfolio_return": portfolio_returns.to_numpy(),
            "portfolio_value": portfolio_values,
        },
        columns=OUTPUT_COLUMNS,
    )
    result["elapsed_calendar_days"] = pd.array(
        intervals["elapsed_calendar_days"], dtype="Int64"
    )
    return result.reset_index(drop=True)
