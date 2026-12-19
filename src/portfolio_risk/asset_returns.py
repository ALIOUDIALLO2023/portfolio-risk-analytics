from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd

ASSET_SYMBOLS = ("XEQT.TO", "ZAG.TO")
START_DATE = date(2020, 1, 2)
END_DATE = date(2026, 12, 7)
REQUIRED_COLUMNS = {"date", "symbol", "currency", "close", "simple_return"}


@dataclass(frozen=True)
class AlignmentDiagnostics:
    input_row_count: int
    excluded_symbol_row_count: int
    excluded_out_of_period_row_count: int
    observations_per_symbol: tuple[tuple[str, int], ...]
    missing_source_return_dates: tuple[tuple[str, tuple[str, ...]], ...]
    non_finite_source_return_dates: tuple[tuple[str, tuple[str, ...]], ...]


@dataclass(frozen=True)
class AlignedAssetReturns:
    data: pd.DataFrame
    diagnostics: AlignmentDiagnostics


def _utc_date_labels(values: pd.Series) -> pd.Series:
    utc_dates: list[pd.Timestamp] = []
    for row_index, value in values.items():
        if pd.isna(value):
            raise ValueError(f"Selected observation at row {row_index} has a missing date")

        timestamp = pd.Timestamp(value)
        if timestamp.tz is None:
            raise ValueError(
                f"Selected observation at row {row_index} has a timezone-naive date"
            )
        utc_dates.append(timestamp.tz_convert("UTC").normalize())

    return pd.Series(pd.DatetimeIndex(utc_dates), index=values.index, name="date")


def build_aligned_asset_returns(
    source: pd.DataFrame,
    *,
    start_date: date = START_DATE,
    end_date: date = END_DATE,
) -> AlignedAssetReturns:
    """Validate the selected CAD price observations and calculate aligned simple returns."""
    missing_columns = REQUIRED_COLUMNS - set(source.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing_columns))}")
    if start_date > end_date:
        raise ValueError("The start date must be on or before the end date")
    if source["symbol"].isna().any() or source["symbol"].astype(str).str.strip().eq("").any():
        raise ValueError("Symbols cannot be missing or empty")

    input_row_count = len(source)
    selected = source.loc[source["symbol"].isin(ASSET_SYMBOLS)].copy().reset_index(drop=True)
    excluded_symbol_row_count = input_row_count - len(selected)
    if selected.empty:
        raise ValueError(f"No observations found for selected assets: {', '.join(ASSET_SYMBOLS)}")

    selected["date"] = _utc_date_labels(selected["date"])
    requested_start = pd.Timestamp(start_date, tz="UTC")
    requested_end = pd.Timestamp(end_date, tz="UTC")
    in_period = selected["date"].between(requested_start, requested_end, inclusive="both")
    excluded_out_of_period_row_count = int((~in_period).sum())
    selected = selected.loc[in_period].copy()
    if selected.empty:
        raise ValueError("No selected observations fall within the approved date range")

    if selected.duplicated(["date", "symbol"]).any():
        duplicates = selected.loc[
            selected.duplicated(["date", "symbol"], keep=False), ["date", "symbol"]
        ]
        details = ", ".join(
            f"{row.symbol} on {row.date.date().isoformat()}"
            for row in duplicates.itertuples(index=False)
        )
        raise ValueError(f"Selected symbol/date rows must be unique: {details}")

    if selected["currency"].isna().any() or not selected["currency"].eq("CAD").all():
        invalid = selected.loc[
            selected["currency"].isna() | selected["currency"].ne("CAD"),
            ["symbol", "date", "currency"],
        ]
        details = ", ".join(
            f"{row.symbol} on {row.date.date().isoformat()} ({row.currency})"
            for row in invalid.itertuples(index=False)
        )
        raise ValueError(f"Selected observations must use CAD currency: {details}")

    selected["close"] = pd.to_numeric(selected["close"], errors="raise")
    close_values = selected["close"].to_numpy(dtype=float)
    invalid_close = ~np.isfinite(close_values) | (close_values <= 0)
    if invalid_close.any():
        invalid = selected.loc[invalid_close, ["symbol", "date", "close"]]
        details = ", ".join(
            f"{row.symbol} on {row.date.date().isoformat()} ({row.close})"
            for row in invalid.itertuples(index=False)
        )
        raise ValueError(f"Selected close prices must be finite and greater than zero: {details}")

    selected["simple_return"] = pd.to_numeric(selected["simple_return"], errors="raise")
    observations_per_symbol = selected.groupby("symbol", sort=True)["date"].agg(
        lambda values: set(values)
    )
    if set(observations_per_symbol.index) != set(ASSET_SYMBOLS):
        missing_assets = sorted(set(ASSET_SYMBOLS) - set(observations_per_symbol.index))
        raise ValueError(f"Missing selected assets: {', '.join(missing_assets)}")

    start_timestamp = requested_start
    end_timestamp = requested_end
    for symbol in ASSET_SYMBOLS:
        dates = observations_per_symbol[symbol]
        if start_timestamp not in dates or end_timestamp not in dates:
            missing_bounds = [
                boundary.date().isoformat()
                for boundary in (start_timestamp, end_timestamp)
                if boundary not in dates
            ]
            raise ValueError(
                f"{symbol} is missing required boundary date(s): {', '.join(missing_bounds)}"
            )
        if len(dates) < 2:
            raise ValueError(f"{symbol} must have at least two valid observations")

    reference_dates = observations_per_symbol[ASSET_SYMBOLS[0]]
    for symbol in ASSET_SYMBOLS[1:]:
        symbol_dates = observations_per_symbol[symbol]
        if symbol_dates != reference_dates:
            missing_dates = sorted(reference_dates - symbol_dates)
            additional_dates = sorted(symbol_dates - reference_dates)
            details = []
            if missing_dates:
                details.append(
                    f"missing for {symbol}: "
                    + ", ".join(value.date().isoformat() for value in missing_dates)
                )
            if additional_dates:
                details.append(
                    f"not present for {ASSET_SYMBOLS[0]}: "
                    + ", ".join(value.date().isoformat() for value in additional_dates)
                )
            raise ValueError(f"Selected asset date sets do not match ({'; '.join(details)})")

    missing_source_return_dates = []
    non_finite_source_return_dates = []
    for symbol in ASSET_SYMBOLS:
        asset_rows = selected.loc[selected["symbol"].eq(symbol)].sort_values("date")
        missing_dates = tuple(
            value.date().isoformat()
            for value in asset_rows.loc[asset_rows["simple_return"].isna(), "date"]
        )
        non_finite_mask = asset_rows["simple_return"].notna() & ~np.isfinite(
            asset_rows["simple_return"].to_numpy(dtype=float)
        )
        non_finite_dates = tuple(
            value.date().isoformat()
            for value in asset_rows.loc[non_finite_mask, "date"]
        )
        missing_source_return_dates.append((symbol, missing_dates))
        non_finite_source_return_dates.append((symbol, non_finite_dates))

    result = selected.loc[:, ["date", "symbol", "currency", "close"]].sort_values(
        ["symbol", "date"], kind="mergesort"
    )
    grouped = result.groupby("symbol", sort=False)
    result["interval_start_date"] = grouped["date"].shift(1)
    result["interval_end_date"] = result["date"]
    result["elapsed_calendar_days"] = (
        result["interval_end_date"] - result["interval_start_date"]
    ).dt.days.astype("Int64")
    result["asset_return"] = grouped["close"].pct_change(fill_method=None)
    result = result.sort_values(["date", "symbol"], kind="mergesort").reset_index(drop=True)

    diagnostics = AlignmentDiagnostics(
        input_row_count=input_row_count,
        excluded_symbol_row_count=excluded_symbol_row_count,
        excluded_out_of_period_row_count=excluded_out_of_period_row_count,
        observations_per_symbol=tuple(
            (symbol, len(observations_per_symbol[symbol])) for symbol in ASSET_SYMBOLS
        ),
        missing_source_return_dates=tuple(missing_source_return_dates),
        non_finite_source_return_dates=tuple(non_finite_source_return_dates),
    )
    return AlignedAssetReturns(data=result, diagnostics=diagnostics)
