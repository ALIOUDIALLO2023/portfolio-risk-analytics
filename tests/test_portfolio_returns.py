from datetime import date

import numpy as np
import pandas as pd
import pytest

from portfolio_risk.asset_returns import build_aligned_asset_returns
from portfolio_risk.portfolio_returns import (
    INITIAL_PORTFOLIO_VALUE,
    TARGET_WEIGHTS,
    build_portfolio_returns,
)


def aligned_returns(
    dates: list[str],
    xeqt_closes: list[float],
    zag_closes: list[float],
) -> pd.DataFrame:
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
    result = build_aligned_asset_returns(
        pd.DataFrame(rows),
        start_date=date.fromisoformat(dates[0]),
        end_date=date.fromisoformat(dates[-1]),
    )
    return result.data


def test_calculates_weighted_return_and_initial_value():
    result = build_portfolio_returns(
        aligned_returns(
            ["2024-01-02", "2024-01-03"],
            [100.0, 102.0],
            [100.0, 99.0],
        )
    )

    assert pd.isna(result.loc[0, "portfolio_return"])
    assert result.loc[0, "portfolio_value"] == INITIAL_PORTFOLIO_VALUE
    assert result.loc[1, "portfolio_return"] == pytest.approx(0.008)
    assert result.loc[1, "portfolio_value"] == pytest.approx(100_800.0)
    assert result.loc[1, "xeqt_return"] == pytest.approx(0.02)
    assert result.loc[1, "zag_return"] == pytest.approx(-0.01)


def test_compounds_values_over_multiple_rebalanced_intervals():
    result = build_portfolio_returns(
        aligned_returns(
            ["2024-01-02", "2024-01-03", "2024-01-04"],
            [100.0, 102.0, 99.96],
            [100.0, 99.0, 100.98],
        )
    )

    first_interval_return = 0.60 * 0.02 + 0.40 * -0.01
    second_interval_return = 0.60 * -0.02 + 0.40 * 0.02
    assert result["portfolio_return"].iloc[1:].tolist() == pytest.approx(
        [first_interval_return, second_interval_return]
    )
    assert result["portfolio_value"].tolist() == pytest.approx(
        [
            100_000.0,
            100_000.0 * (1 + first_interval_return),
            100_000.0 * (1 + first_interval_return) * (1 + second_interval_return),
        ]
    )


def test_custom_target_weights_apply_to_the_interval_ending_on_each_date():
    result = build_portfolio_returns(
        aligned_returns(
            ["2024-01-02", "2024-01-03", "2024-01-04"],
            [100.0, 110.0, 99.0],
            [100.0, 100.0, 110.0],
        ),
        target_weights={"XEQT.TO": 0.25, "ZAG.TO": 0.75},
    )

    assert result.loc[1, "portfolio_return"] == pytest.approx(0.025)
    assert result.loc[2, "portfolio_return"] == pytest.approx(0.05)
    assert TARGET_WEIGHTS == {"XEQT.TO": 0.60, "ZAG.TO": 0.40}


def test_preserves_interval_boundaries_and_calendar_days():
    result = build_portfolio_returns(
        aligned_returns(
            ["2024-01-05", "2024-01-08"],
            [100.0, 101.0],
            [100.0, 99.0],
        )
    )

    assert pd.isna(result.loc[0, "interval_start_date"])
    assert result.loc[1, "interval_start_date"] == pd.Timestamp("2024-01-05", tz="UTC")
    assert result.loc[1, "interval_end_date"] == pd.Timestamp("2024-01-08", tz="UTC")
    assert result.loc[1, "elapsed_calendar_days"] == 3
    assert str(result["elapsed_calendar_days"].dtype) == "Int64"


@pytest.mark.parametrize(
    "weights",
    [
        {"XEQT.TO": 0.6},
        {"XEQT.TO": 0.6, "ZAG.TO": 0.5},
        {"XEQT.TO": -0.1, "ZAG.TO": 1.1},
        {"XEQT.TO": np.inf, "ZAG.TO": 0.0},
    ],
)
def test_rejects_invalid_weights(weights):
    source = aligned_returns(["2024-01-02", "2024-01-03"], [100.0, 102.0], [100.0, 99.0])

    with pytest.raises(ValueError, match="Target weight"):
        build_portfolio_returns(source, target_weights=weights)


@pytest.mark.parametrize("initial_value", [0.0, -1.0, np.inf, np.nan])
def test_rejects_invalid_initial_value(initial_value):
    source = aligned_returns(["2024-01-02", "2024-01-03"], [100.0, 102.0], [100.0, 99.0])

    with pytest.raises(ValueError, match="initial portfolio value"):
        build_portfolio_returns(source, initial_value=initial_value)


def test_rejects_missing_or_non_finite_return():
    source = aligned_returns(["2024-01-02", "2024-01-03"], [100.0, 102.0], [100.0, 99.0])
    source.loc[
        (source["symbol"] == "XEQT.TO")
        & source["interval_end_date"].eq(pd.Timestamp("2024-01-03", tz="UTC")),
        "asset_return",
    ] = np.nan

    with pytest.raises(ValueError, match="returns must be finite"):
        build_portfolio_returns(source)


def test_rejects_non_finite_return():
    source = aligned_returns(["2024-01-02", "2024-01-03"], [100.0, 102.0], [100.0, 99.0])
    source.loc[
        (source["symbol"] == "XEQT.TO")
        & source["interval_end_date"].eq(pd.Timestamp("2024-01-03", tz="UTC")),
        "asset_return",
    ] = np.inf

    with pytest.raises(ValueError, match="returns must be finite"):
        build_portfolio_returns(source)


def test_rejects_asset_return_at_or_below_total_loss():
    source = aligned_returns(["2024-01-02", "2024-01-03"], [100.0, 102.0], [100.0, 99.0])
    source.loc[
        (source["symbol"] == "XEQT.TO")
        & source["interval_end_date"].eq(pd.Timestamp("2024-01-03", tz="UTC")),
        "asset_return",
    ] = -1.0

    with pytest.raises(ValueError, match="greater than -1"):
        build_portfolio_returns(source)


def test_rejects_incompatible_asset_intervals():
    source = aligned_returns(
        ["2024-01-02", "2024-01-03", "2024-01-04"],
        [100.0, 102.0, 103.0],
        [100.0, 99.0, 98.0],
    )
    source.loc[
        (source["symbol"] == "ZAG.TO")
        & source["interval_end_date"].eq(pd.Timestamp("2024-01-04", tz="UTC")),
        "interval_start_date",
    ] = pd.Timestamp("2024-01-02", tz="UTC")

    with pytest.raises(ValueError, match="preceding valuation"):
        build_portfolio_returns(source)


def test_rejects_out_of_order_valuation_dates():
    source = aligned_returns(
        ["2024-01-02", "2024-01-03", "2024-01-04"],
        [100.0, 102.0, 103.0],
        [100.0, 99.0, 98.0],
    )
    source = source.loc[source["date"].ne(pd.Timestamp("2024-01-03", tz="UTC"))]
    source = pd.concat(
        [
            source,
            aligned_returns(
                ["2024-01-02", "2024-01-03"],
                [100.0, 102.0],
                [100.0, 99.0],
            ).loc[lambda data: data["date"].eq(pd.Timestamp("2024-01-03", tz="UTC"))],
        ],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="chronological order"):
        build_portfolio_returns(source)


def test_rejects_missing_asset_on_valuation_date():
    source = aligned_returns(["2024-01-02", "2024-01-03"], [100.0, 102.0], [100.0, 99.0])
    source = source.loc[source["symbol"] != "ZAG.TO"].iloc[:1]

    with pytest.raises(ValueError, match="exactly one row per selected asset"):
        build_portfolio_returns(source)
