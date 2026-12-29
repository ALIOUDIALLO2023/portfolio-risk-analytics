from __future__ import annotations

from dataclasses import dataclass
from math import expm1, isfinite, log, sqrt

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class PerformanceResult:
    start_date: pd.Timestamp
    end_date: pd.Timestamp
    observation_count: int
    elapsed_calendar_days: int
    total_return: float
    annualized_return: float
    short_history: bool
    maximum_drawdown: float
    drawdowns: pd.DataFrame


@dataclass(frozen=True)
class MonthlyVolatilityResult:
    start_date: pd.Timestamp
    end_date: pd.Timestamp
    monthly_return_count: int
    monthly_returns: pd.Series
    monthly_volatility: float
    annualized_volatility: float


@dataclass(frozen=True)
class RollingVolatilityResult:
    start_date: pd.Timestamp
    end_date: pd.Timestamp
    monthly_return_count: int
    window_months: int
    monthly_returns: pd.Series
    annualized_rolling_volatility: pd.Series


@dataclass(frozen=True)
class SharpeResult:
    start_date: pd.Timestamp
    end_date: pd.Timestamp
    monthly_return_count: int
    portfolio_monthly_returns: pd.Series
    corra_monthly_returns: pd.Series
    excess_monthly_returns: pd.Series
    sharpe_ratio: float | None


def calculate_performance(portfolio: pd.DataFrame) -> PerformanceResult:
    """Calculate returns and observed drawdowns from IT-02 valuation dates and values."""
    required = {"date", "portfolio_value"}
    if not portfolio.columns.is_unique:
        raise ValueError("Portfolio columns must be unique")
    missing = required - set(portfolio.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if len(portfolio) < 2:
        raise ValueError("At least two valuations on distinct dates are required")

    dates = portfolio["date"]
    if not isinstance(dates.dtype, pd.DatetimeTZDtype) or str(dates.dt.tz) != "UTC":
        raise ValueError("Valuation dates must be UTC-aware timestamps")
    if dates.isna().any():
        raise ValueError("Valuation dates cannot be missing")
    if not dates.eq(dates.dt.normalize()).all():
        raise ValueError("Valuation dates must be UTC calendar-date labels at midnight")
    if dates.duplicated().any() or not dates.is_monotonic_increasing:
        raise ValueError("Valuation dates must be unique and strictly increasing")

    values = portfolio["portfolio_value"]
    if values.map(lambda value: isinstance(value, (bool, np.bool_))).any():
        raise ValueError("Portfolio values must be finite positive numbers")
    try:
        numeric_values = pd.to_numeric(values, errors="raise")
        if np.iscomplexobj(numeric_values):
            raise ValueError("Complex portfolio values are not supported")
        numbers = numeric_values.to_numpy(dtype=float, na_value=np.nan)
    except (OverflowError, TypeError, ValueError) as error:
        raise ValueError("Portfolio values must be finite positive numbers") from error
    if not np.isfinite(numbers).all() or (numbers <= 0).any():
        raise ValueError("Portfolio values must be finite positive numbers")

    start_date = dates.iloc[0]
    end_date = dates.iloc[-1]
    elapsed_days = (end_date - start_date).days
    ratio = float(numbers[-1]) / float(numbers[0])
    if not isfinite(ratio) or ratio == 0:
        raise ValueError("Portfolio value ratio is outside the supported numeric range")
    try:
        annualized_return = expm1(log(ratio) * 365.25 / elapsed_days)
    except OverflowError as error:
        raise ValueError("Annualized return is outside the supported numeric range") from error
    if not isfinite(annualized_return):
        raise ValueError("Annualized return is outside the supported numeric range")

    signed_drawdowns = numbers / np.maximum.accumulate(numbers) - 1.0
    drawdowns = pd.DataFrame(
        {"date": dates.reset_index(drop=True), "drawdown": signed_drawdowns}
    )
    return PerformanceResult(
        start_date=start_date,
        end_date=end_date,
        observation_count=len(portfolio),
        elapsed_calendar_days=elapsed_days,
        total_return=ratio - 1.0,
        annualized_return=annualized_return,
        short_history=elapsed_days < 365,
        maximum_drawdown=float(signed_drawdowns.min()),
        drawdowns=drawdowns,
    )


def calculate_monthly_volatility(
    portfolio: pd.DataFrame,
    *,
    minimum_monthly_returns: int = 12,
    maximum_endpoint_age_days: int = 5,
) -> MonthlyVolatilityResult:
    """Calculate monthly-endpoint volatility using fully covered calendar months."""
    if isinstance(minimum_monthly_returns, bool) or not isinstance(
        minimum_monthly_returns, (int, np.integer)
    ):
        raise ValueError("minimum_monthly_returns must be a positive integer")
    if minimum_monthly_returns < 1:
        raise ValueError("minimum_monthly_returns must be a positive integer")
    if isinstance(maximum_endpoint_age_days, bool) or not isinstance(
        maximum_endpoint_age_days, (int, np.integer)
    ):
        raise ValueError("maximum_endpoint_age_days must be a non-negative integer")
    if maximum_endpoint_age_days < 0:
        raise ValueError("maximum_endpoint_age_days must be a non-negative integer")

    required = {"date", "portfolio_value"}
    if not portfolio.columns.is_unique:
        raise ValueError("Portfolio columns must be unique")
    missing = required - set(portfolio.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if portfolio.empty:
        raise ValueError("At least one valuation is required")

    dates = portfolio["date"]
    if not isinstance(dates.dtype, pd.DatetimeTZDtype) or str(dates.dt.tz) != "UTC":
        raise ValueError("Valuation dates must be UTC-aware timestamps")
    if dates.isna().any():
        raise ValueError("Valuation dates cannot be missing")
    if dates.isna().any():
        raise ValueError("Valuation dates cannot be missing")
    if not dates.eq(dates.dt.normalize()).all():
        raise ValueError("Valuation dates must be UTC calendar-date labels at midnight")
    if dates.duplicated().any() or not dates.is_monotonic_increasing:
        raise ValueError("Valuation dates must be unique and strictly increasing")

    values = portfolio["portfolio_value"]
    if values.map(lambda value: isinstance(value, (bool, np.bool_))).any():
        raise ValueError("Portfolio values must be finite positive numbers")
    try:
        numeric_values = pd.to_numeric(values, errors="raise")
        if np.iscomplexobj(numeric_values):
            raise ValueError("Complex portfolio values are not supported")
        numbers = numeric_values.to_numpy(dtype=float, na_value=np.nan)
    except (OverflowError, TypeError, ValueError) as error:
        raise ValueError("Portfolio values must be finite positive numbers") from error
    if not np.isfinite(numbers).all() or (numbers <= 0).any():
        raise ValueError("Portfolio values must be finite positive numbers")

    start_date = dates.iloc[0]
    end_date = dates.iloc[-1]
    start_month = pd.Timestamp(
        year=start_date.year, month=start_date.month, day=1, tz="UTC"
    )
    end_month = pd.Timestamp(
        year=end_date.year, month=end_date.month, day=1, tz="UTC"
    )
    month_starts = pd.date_range(start=start_month, end=end_month, freq="MS")

    eligible_starts: list[pd.Timestamp] = []
    for month_start in month_starts:
        month_end = month_start + pd.offsets.MonthEnd(0)
        if start_date <= month_start and end_date >= month_end:
            eligible_starts.append(month_start)

    if not eligible_starts:
        raise ValueError("At least one fully covered calendar month is required")

    monthly_returns: list[float] = []
    month_labels: list[pd.Timestamp] = []
    for month_start in eligible_starts:
        month_end = month_start + pd.offsets.MonthEnd(0)
        previous_month_start = month_start - pd.offsets.MonthBegin(1)
        previous_month_end = month_start - pd.offsets.Day(1)

        target_mask = dates.ge(month_start) & dates.lt(month_end + pd.DateOffset(days=1))
        previous_mask = dates.ge(previous_month_start) & dates.le(previous_month_end)
        if not target_mask.any():
            raise ValueError(
                f"No valuation observed in fully covered month {month_start.strftime('%Y-%m')}"
            )
        if not previous_mask.any():
            raise ValueError(
                f"No starting valuation observed in preceding month "
                f"{previous_month_start.strftime('%Y-%m')}"
            )

        target_indices = np.flatnonzero(target_mask.to_numpy())
        previous_indices = np.flatnonzero(previous_mask.to_numpy())
        target_index = int(target_indices[-1])
        previous_index = int(previous_indices[-1])

        target_endpoint = dates.iloc[target_index]
        previous_endpoint = dates.iloc[previous_index]
        target_age = (month_end.normalize() - target_endpoint.normalize()).days
        previous_age = (
            previous_month_end.normalize() - previous_endpoint.normalize()
        ).days

        if target_age < 0 or target_age > maximum_endpoint_age_days:
            raise ValueError(
                f"Valuation endpoint for {month_start.strftime('%Y-%m')} is outside "
                f"the permitted age of {maximum_endpoint_age_days} calendar days"
            )
        if previous_age < 0 or previous_age > maximum_endpoint_age_days:
            raise ValueError(
                f"Starting valuation endpoint for "
                f"{previous_month_start.strftime('%Y-%m')} is outside "
                f"the permitted age of {maximum_endpoint_age_days} calendar days"
            )

        start_value = float(numbers[previous_index])
        end_value = float(numbers[target_index])
        monthly_return = end_value / start_value - 1.0
        if not isfinite(monthly_return):
            raise ValueError("Monthly return is outside the supported numeric range")
        monthly_returns.append(monthly_return)
        month_labels.append(month_start)

    if len(monthly_returns) < minimum_monthly_returns:
        raise ValueError(
            f"At least {minimum_monthly_returns} complete monthly returns are required; "
            f"only {len(monthly_returns)} were available"
        )

    monthly_array = np.asarray(monthly_returns, dtype=float)
    monthly_volatility = float(monthly_array.std(ddof=1))
    annualized_volatility = monthly_volatility * sqrt(12)
    if not isfinite(annualized_volatility):
        raise ValueError("Annualized monthly volatility is outside the supported numeric range")

    monthly_series = pd.Series(monthly_array, index=pd.DatetimeIndex(month_labels), name="monthly_return")
    return MonthlyVolatilityResult(
        start_date=start_date,
        end_date=end_date,
        monthly_return_count=len(monthly_returns),
        monthly_returns=monthly_series,
        monthly_volatility=monthly_volatility,
        annualized_volatility=annualized_volatility,
    )


def calculate_rolling_volatility(portfolio: pd.DataFrame) -> RollingVolatilityResult:
    """Calculate annualized volatility for consecutive 12-month return windows."""
    window_months = 12
    monthly = calculate_monthly_volatility(portfolio)
    rolling = (
        monthly.monthly_returns.rolling(window=window_months, min_periods=window_months)
        .std(ddof=1)
        .iloc[window_months - 1:]
        * sqrt(12)
    )
    if not np.isfinite(rolling.to_numpy()).all():
        raise ValueError("Rolling volatility is outside the supported numeric range")
    rolling.name = "annualized_rolling_volatility"
    return RollingVolatilityResult(
        start_date=monthly.start_date,
        end_date=monthly.end_date,
        monthly_return_count=monthly.monthly_return_count,
        window_months=window_months,
        monthly_returns=monthly.monthly_returns,
        annualized_rolling_volatility=rolling,
    )


def calculate_sharpe_ratio(
    portfolio: pd.DataFrame,
    corra: pd.DataFrame,
    *,
    minimum_monthly_returns: int = 12,
    maximum_endpoint_age_days: int = 5,
    maximum_corra_gap_days: int = 5,
) -> SharpeResult:
    """Calculate an historical monthly Sharpe using daily Bank of Canada CORRA observations."""
    if isinstance(minimum_monthly_returns, bool) or not isinstance(
        minimum_monthly_returns, (int, np.integer)
    ):
        raise ValueError("minimum_monthly_returns must be a positive integer")
    if minimum_monthly_returns < 1:
        raise ValueError("minimum_monthly_returns must be a positive integer")
    if isinstance(maximum_endpoint_age_days, bool) or not isinstance(
        maximum_endpoint_age_days, (int, np.integer)
    ):
        raise ValueError("maximum_endpoint_age_days must be a non-negative integer")
    if maximum_endpoint_age_days < 0:
        raise ValueError("maximum_endpoint_age_days must be a non-negative integer")
    if isinstance(maximum_corra_gap_days, bool) or not isinstance(
        maximum_corra_gap_days, (int, np.integer)
    ):
        raise ValueError("maximum_corra_gap_days must be a positive integer")
    if maximum_corra_gap_days < 1:
        raise ValueError("maximum_corra_gap_days must be a positive integer")

    for frame_name, frame in (("Portfolio", portfolio), ("CORRA", corra)):
        if not frame.columns.is_unique:
            raise ValueError(f"{frame_name} columns must be unique")

    missing_portfolio = {"date", "portfolio_value"} - set(portfolio.columns)
    if missing_portfolio:
        raise ValueError(
            f"Missing required portfolio columns: {', '.join(sorted(missing_portfolio))}"
        )
    missing_corra = {"date", "corra"} - set(corra.columns)
    if missing_corra:
        raise ValueError(f"Missing required CORRA columns: {', '.join(sorted(missing_corra))}")
    if portfolio.empty:
        raise ValueError("At least one portfolio valuation is required")
    if corra.empty:
        raise ValueError("At least one CORRA observation is required")

    dates = portfolio["date"]
    corra_dates = corra["date"]
    if not isinstance(dates.dtype, pd.DatetimeTZDtype) or str(dates.dt.tz) != "UTC":
        raise ValueError("Portfolio valuation dates must be UTC-aware timestamps")
    if not isinstance(corra_dates.dtype, pd.DatetimeTZDtype) or str(corra_dates.dt.tz) != "UTC":
        raise ValueError("CORRA dates must be UTC-aware timestamps")
    if dates.isna().any() or corra_dates.isna().any():
        raise ValueError("Valuation and CORRA dates cannot be missing")
    if not dates.eq(dates.dt.normalize()).all():
        raise ValueError("Portfolio valuation dates must be UTC calendar-date labels at midnight")
    if not corra_dates.eq(corra_dates.dt.normalize()).all():
        raise ValueError("CORRA dates must be UTC calendar-date labels at midnight")
    if dates.duplicated().any() or not dates.is_monotonic_increasing:
        raise ValueError("Portfolio valuation dates must be unique and strictly increasing")
    if corra_dates.duplicated().any() or not corra_dates.is_monotonic_increasing:
        raise ValueError("CORRA dates must be unique and strictly increasing")

    portfolio_values = portfolio["portfolio_value"]
    if portfolio_values.map(lambda value: isinstance(value, (bool, np.bool_))).any():
        raise ValueError("Portfolio values must be finite positive numbers")
    corra_values = corra["corra"]
    if corra_values.map(lambda value: isinstance(value, (bool, np.bool_))).any():
        raise ValueError("CORRA values must be finite and non-negative")
    try:
        numeric_portfolio = pd.to_numeric(portfolio_values, errors="raise")
        numeric_corra = pd.to_numeric(corra_values, errors="raise")
        if np.iscomplexobj(numeric_portfolio) or np.iscomplexobj(numeric_corra):
            raise ValueError("Complex numeric values are not supported")
        portfolio_numbers = numeric_portfolio.to_numpy(dtype=float, na_value=np.nan)
        corra_numbers = numeric_corra.to_numpy(dtype=float, na_value=np.nan)
    except (OverflowError, TypeError, ValueError) as error:
        raise ValueError("Portfolio and CORRA values must be finite numeric values") from error
    if not np.isfinite(portfolio_numbers).all() or (portfolio_numbers <= 0).any():
        raise ValueError("Portfolio values must be finite positive numbers")
    if not np.isfinite(corra_numbers).all() or (corra_numbers < 0).any():
        raise ValueError("CORRA values must be finite and non-negative")

    start_date = dates.iloc[0]
    end_date = dates.iloc[-1]
    start_month = pd.Timestamp(year=start_date.year, month=start_date.month, day=1, tz="UTC")
    end_month = pd.Timestamp(year=end_date.year, month=end_date.month, day=1, tz="UTC")
    month_starts = pd.date_range(start=start_month, end=end_month, freq="MS")

    eligible_starts: list[pd.Timestamp] = []
    for month_start in month_starts:
        month_end = month_start + pd.offsets.MonthEnd(0)
        if start_date <= month_start and end_date >= month_end:
            eligible_starts.append(month_start)
    if not eligible_starts:
        raise ValueError("At least one fully covered calendar month is required")

    portfolio_returns: list[float] = []
    corra_returns: list[float] = []
    month_labels: list[pd.Timestamp] = []
    for month_start in eligible_starts:
        month_end = month_start + pd.offsets.MonthEnd(0)
        previous_month_start = month_start - pd.offsets.MonthBegin(1)
        previous_month_end = month_start - pd.offsets.Day(1)

        target_mask = dates.ge(month_start) & dates.lt(month_end + pd.DateOffset(days=1))
        previous_mask = dates.ge(previous_month_start) & dates.le(previous_month_end)
        if not target_mask.any():
            raise ValueError(
                f"No valuation observed in fully covered month {month_start.strftime('%Y-%m')}"
            )
        if not previous_mask.any():
            raise ValueError(
                f"No starting valuation observed in preceding month "
                f"{previous_month_start.strftime('%Y-%m')}"
            )

        target_index = int(np.flatnonzero(target_mask.to_numpy())[-1])
        previous_index = int(np.flatnonzero(previous_mask.to_numpy())[-1])
        target_endpoint = dates.iloc[target_index]
        previous_endpoint = dates.iloc[previous_index]

        target_age = (month_end.normalize() - target_endpoint.normalize()).days
        previous_age = (previous_month_end.normalize() - previous_endpoint.normalize()).days
        if target_age < 0 or target_age > maximum_endpoint_age_days:
            raise ValueError(
                f"Valuation endpoint for {month_start.strftime('%Y-%m')} is outside "
                f"the permitted age of {maximum_endpoint_age_days} calendar days"
            )
        if previous_age < 0 or previous_age > maximum_endpoint_age_days:
            raise ValueError(
                f"Starting valuation endpoint for "
                f"{previous_month_start.strftime('%Y-%m')} is outside "
                f"the permitted age of {maximum_endpoint_age_days} calendar days"
            )

        portfolio_return = (
            float(portfolio_numbers[target_index]) / float(portfolio_numbers[previous_index]) - 1.0
        )

        first_rate_index = int(corra_dates.searchsorted(previous_endpoint, side="right")) - 1
        if first_rate_index < 0:
            raise ValueError(
                f"No CORRA observation on or before portfolio period start "
                f"{previous_endpoint.date().isoformat()}"
            )
        final_rate_index = int(corra_dates.searchsorted(target_endpoint, side="left"))
        risk_indices = np.arange(first_rate_index, final_rate_index, dtype=int)
        if len(risk_indices) == 0:
            raise ValueError(
                f"No CORRA accrual observations between "
                f"{previous_endpoint.date().isoformat()} and "
                f"{target_endpoint.date().isoformat()}"
            )

        risk_factor = 1.0
        for risk_index in risk_indices:
            annual_rate = float(corra_numbers[risk_index])
            if risk_index + 1 >= len(corra_dates):
                raise ValueError(
                    f"CORRA data does not cover the period ending "
                    f"{target_endpoint.date().isoformat()}"
                )
            next_rate_date = corra_dates.iloc[risk_index + 1]
            rate_gap_days = (next_rate_date - corra_dates.iloc[risk_index]).days
            if rate_gap_days > maximum_corra_gap_days:
                raise ValueError(
                    f"CORRA observation gap of {rate_gap_days} calendar days exceeds "
                    f"the permitted {maximum_corra_gap_days}-day limit"
                )
            accrual_start = max(corra_dates.iloc[risk_index], previous_endpoint)
            accrual_end = min(next_rate_date, target_endpoint)
            accrual_days = (accrual_end - accrual_start).days
            if accrual_days <= 0:
                raise ValueError("CORRA observation dates must define positive accrual intervals")
            period_factor = 1.0 + annual_rate / 100.0 * accrual_days / 365.0
            if not isfinite(period_factor) or period_factor <= 0:
                raise ValueError("CORRA rate produces an invalid ACT/365 accrual factor")
            risk_factor *= period_factor
            if not isfinite(risk_factor):
                raise ValueError("Compounded CORRA return is outside the supported numeric range")
        corra_return = risk_factor - 1.0

        if not isfinite(portfolio_return) or not isfinite(corra_return):
            raise ValueError("Portfolio or CORRA monthly return is outside the supported numeric range")
        portfolio_returns.append(portfolio_return)
        corra_returns.append(corra_return)
        month_labels.append(month_start)

    if len(portfolio_returns) < minimum_monthly_returns:
        raise ValueError(
            f"At least {minimum_monthly_returns} complete monthly returns are required; "
            f"only {len(portfolio_returns)} were available"
        )

    portfolio_array = np.asarray(portfolio_returns, dtype=float)
    corra_array = np.asarray(corra_returns, dtype=float)
    excess_array = portfolio_array - corra_array
    excess_std = float(excess_array.std(ddof=1))
    sharpe_ratio: float | None
    if excess_std == 0:
        sharpe_ratio = None
    else:
        sharpe_ratio = float(excess_array.mean() / excess_std * sqrt(12))
        if not isfinite(sharpe_ratio):
            raise ValueError("Annualized Sharpe ratio is outside the supported numeric range")

    index = pd.DatetimeIndex(month_labels)
    return SharpeResult(
        start_date=start_date,
        end_date=end_date,
        monthly_return_count=len(portfolio_returns),
        portfolio_monthly_returns=pd.Series(portfolio_array, index=index, name="portfolio_monthly_return"),
        corra_monthly_returns=pd.Series(corra_array, index=index, name="corra_monthly_return"),
        excess_monthly_returns=pd.Series(excess_array, index=index, name="excess_monthly_return"),
        sharpe_ratio=sharpe_ratio,
    )
