from datetime import date

import numpy as np
import pandas as pd
import pytest

from portfolio_risk.asset_returns import build_aligned_asset_returns


def price_frame(
    dates: list[str] | None = None,
    *,
    xeqt_closes: list[float] | None = None,
    zag_closes: list[float] | None = None,
) -> pd.DataFrame:
    dates = dates or ["2024-01-02", "2024-01-03"]
    xeqt_closes = xeqt_closes or [100.0, 102.0]
    zag_closes = zag_closes or [100.0, 99.0]
    rows = []
    for symbol, closes in (("XEQT.TO", xeqt_closes), ("ZAG.TO", zag_closes)):
        for index, (day, close) in enumerate(zip(dates, closes, strict=True)):
            previous_close = closes[index - 1] if index else None
            rows.append(
                {
                    "date": pd.Timestamp(day, tz="UTC"),
                    "symbol": symbol,
                    "currency": "CAD",
                    "close": close,
                    "simple_return": (
                        close / previous_close - 1 if previous_close is not None else np.nan
                    ),
                }
            )
    return pd.DataFrame(rows)


def build(frame: pd.DataFrame) -> pd.DataFrame:
    result = build_aligned_asset_returns(
        frame,
        start_date=date(2024, 1, 2),
        end_date=date(2024, 1, 3),
    )
    return result.data


def test_calculates_returns_from_aligned_closes_and_keeps_first_return_missing():
    result = build_aligned_asset_returns(
        price_frame(),
        start_date=date(2024, 1, 2),
        end_date=date(2024, 1, 3),
    )

    data = result.data
    first_date = data.loc[data["date"].eq(pd.Timestamp("2024-01-02", tz="UTC"))]
    next_date = data.loc[data["date"].eq(pd.Timestamp("2024-01-03", tz="UTC"))]

    assert first_date["asset_return"].isna().all()
    assert first_date["interval_start_date"].isna().all()
    assert first_date["elapsed_calendar_days"].isna().all()
    assert next_date.set_index("symbol")["asset_return"].to_dict() == pytest.approx(
        {"XEQT.TO": 0.02, "ZAG.TO": -0.01}
    )
    assert next_date["interval_start_date"].eq(pd.Timestamp("2024-01-02", tz="UTC")).all()
    assert next_date["interval_end_date"].eq(pd.Timestamp("2024-01-03", tz="UTC")).all()
    assert next_date["elapsed_calendar_days"].eq(1).all()
    assert result.diagnostics.missing_source_return_dates == (
        ("XEQT.TO", ("2024-01-02",)),
        ("ZAG.TO", ("2024-01-02",)),
    )


def test_converts_aware_timestamps_to_utc_before_deriving_dates():
    frame = price_frame(
        dates=["2024-01-02T23:00:00-05:00", "2024-01-03T23:00:00-05:00"]
    )

    result = build_aligned_asset_returns(
        frame,
        start_date=date(2024, 1, 3),
        end_date=date(2024, 1, 4),
    ).data

    assert result["date"].dt.strftime("%Y-%m-%d").unique().tolist() == [
        "2024-01-03",
        "2024-01-04",
    ]


def test_records_multi_day_interval_across_weekend():
    frame = price_frame(
        dates=["2024-01-05", "2024-01-08"],
        xeqt_closes=[100.0, 101.0],
        zag_closes=[100.0, 99.0],
    )

    result = build_aligned_asset_returns(
        frame,
        start_date=date(2024, 1, 5),
        end_date=date(2024, 1, 8),
    ).data

    monday = result.loc[result["date"].eq(pd.Timestamp("2024-01-08", tz="UTC"))]
    assert monday["elapsed_calendar_days"].eq(3).all()


def test_reports_unrelated_and_out_of_period_observations():
    frame = price_frame()
    frame = pd.concat(
        [
            frame,
            pd.DataFrame(
                [
                    {
                        "date": pd.Timestamp("2024-01-03", tz="UTC"),
                        "symbol": "OTHER",
                        "currency": "USD",
                        "close": 5.0,
                        "simple_return": np.nan,
                    },
                    {
                        "date": pd.Timestamp("2024-01-01", tz="UTC"),
                        "symbol": "XEQT.TO",
                        "currency": "CAD",
                        "close": 99.0,
                        "simple_return": np.nan,
                    },
                ]
            ),
        ],
        ignore_index=True,
    )

    result = build_aligned_asset_returns(
        frame,
        start_date=date(2024, 1, 2),
        end_date=date(2024, 1, 3),
    )

    assert result.diagnostics.input_row_count == 6
    assert result.diagnostics.excluded_symbol_row_count == 1
    assert result.diagnostics.excluded_out_of_period_row_count == 1
    assert len(result.data) == 4


@pytest.mark.parametrize("invalid_close", [0.0, -1.0, np.inf, np.nan])
def test_rejects_non_positive_or_non_finite_selected_closes(invalid_close):
    frame = price_frame()
    frame.loc[(frame["symbol"] == "XEQT.TO") & frame["date"].eq(
        pd.Timestamp("2024-01-03", tz="UTC")
    ), "close"] = invalid_close

    with pytest.raises(ValueError, match="finite and greater than zero"):
        build(frame)


def test_rejects_timezone_naive_selected_dates():
    frame = price_frame()
    frame["date"] = frame["date"].dt.tz_localize(None)

    with pytest.raises(ValueError, match="timezone-naive"):
        build(frame)


def test_rejects_duplicate_symbol_and_utc_date_after_normalization():
    frame = price_frame()
    duplicate = frame.iloc[[0]].copy()
    duplicate["date"] = pd.Timestamp("2024-01-02 13:00:00", tz="UTC")
    frame = pd.concat([frame, duplicate], ignore_index=True)

    with pytest.raises(ValueError, match="rows must be unique"):
        build(frame)


def test_rejects_non_cad_currency():
    frame = price_frame()
    frame.loc[frame["symbol"] == "ZAG.TO", "currency"] = "USD"

    with pytest.raises(ValueError, match="must use CAD"):
        build(frame)


def test_rejects_missing_required_boundary():
    frame = price_frame()
    frame = frame.loc[
        ~(
            (frame["symbol"] == "ZAG.TO")
            & (frame["date"] == pd.Timestamp("2024-01-03", tz="UTC"))
        )
    ]

    with pytest.raises(ValueError, match="ZAG.TO is missing required boundary date"):
        build(frame)


def test_rejects_different_observed_date_sets():
    frame = price_frame(
        dates=["2024-01-02", "2024-01-03", "2024-01-04"],
        xeqt_closes=[100.0, 101.0, 102.0],
        zag_closes=[100.0, 102.0, 103.0],
    )
    frame = frame.loc[
        ~(
            (frame["symbol"] == "ZAG.TO")
            & (frame["date"] == pd.Timestamp("2024-01-03", tz="UTC"))
        )
    ]
    frame.loc[frame["symbol"] == "ZAG.TO", "simple_return"] = np.nan

    with pytest.raises(ValueError, match="date sets do not match"):
        build_aligned_asset_returns(
            frame,
            start_date=date(2024, 1, 2),
            end_date=date(2024, 1, 4),
        )


def test_diagnostics_report_non_finite_source_returns_without_using_them():
    frame = price_frame()
    frame.loc[
        (frame["symbol"] == "XEQT.TO")
        & (frame["date"] == pd.Timestamp("2024-01-03", tz="UTC")),
        "simple_return",
    ] = np.inf

    result = build_aligned_asset_returns(
        frame,
        start_date=date(2024, 1, 2),
        end_date=date(2024, 1, 3),
    )

    assert result.diagnostics.non_finite_source_return_dates == (
        ("XEQT.TO", ("2024-01-03",)),
        ("ZAG.TO", ()),
    )
    assert result.data.loc[
        (result.data["symbol"] == "XEQT.TO")
        & (result.data["date"] == pd.Timestamp("2024-01-03", tz="UTC")),
        "asset_return",
    ].item() == pytest.approx(0.02)


def test_recalculates_return_instead_of_trusting_source_return():
    frame = price_frame()
    frame.loc[
        (frame["symbol"] == "XEQT.TO")
        & (frame["date"] == pd.Timestamp("2024-01-03", tz="UTC")),
        "simple_return",
    ] = 0.75

    result = build_aligned_asset_returns(
        frame,
        start_date=date(2024, 1, 2),
        end_date=date(2024, 1, 3),
    ).data

    xeqt_return = result.loc[
        (result["symbol"] == "XEQT.TO")
        & (result["date"] == pd.Timestamp("2024-01-03", tz="UTC")),
        "asset_return",
    ].item()
    assert xeqt_return == pytest.approx(0.02)
