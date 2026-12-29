from datetime import date
from statistics import stdev

import numpy as np
import pandas as pd
import pytest

from portfolio_risk.asset_returns import build_aligned_asset_returns
from portfolio_risk.performance import (
    calculate_monthly_volatility,
    calculate_performance,
    calculate_rolling_volatility,
    calculate_sharpe_ratio,
)
from portfolio_risk.portfolio_returns import build_portfolio_returns


def portfolio(dates: list[str], values: list[object]) -> pd.DataFrame:
    return pd.DataFrame(
        {"date": pd.to_datetime(dates, utc=True), "portfolio_value": values}
    )


def test_total_cagr_and_signed_drawdowns():
    source = portfolio(
        ["2020-01-01", "2020-06-01", "2020-12-01", "2021-06-01", "2021-12-31"],
        [100_000, 110_000, 99_000, 121_000, 108_900],
    )
    original = source.copy(deep=True)
    result = calculate_performance(source)

    assert result.elapsed_calendar_days == 730
    assert result.observation_count == 5
    assert result.start_date == pd.Timestamp("2020-01-01", tz="UTC")
    assert result.end_date == pd.Timestamp("2021-12-31", tz="UTC")
    assert result.total_return == pytest.approx(0.089)
    assert result.annualized_return == pytest.approx(1.089 ** (365.25 / 730) - 1)
    assert result.drawdowns["drawdown"].tolist() == pytest.approx([0, 0, -0.1, 0, -0.1])
    assert result.drawdowns["date"].tolist() == source["date"].tolist()
    assert result.maximum_drawdown == pytest.approx(-0.1)
    assert result.short_history is False
    pd.testing.assert_frame_equal(source, original)


def test_two_year_example_and_no_loss():
    result = calculate_performance(
        portfolio(["2020-01-01", "2022-01-01"], [100_000, 110_000])
    )
    assert result.total_return == pytest.approx(0.1)
    assert result.annualized_return == pytest.approx(1.1 ** (365.25 / 731) - 1)
    assert result.maximum_drawdown == 0


def test_short_history_is_explicit_and_loss_is_compounded():
    result = calculate_performance(portfolio(["2024-01-01", "2024-01-11"], [100, 90]))
    assert result.short_history is True
    assert result.total_return == pytest.approx(-0.1)
    assert result.annualized_return == pytest.approx(0.9 ** (365.25 / 10) - 1)
    assert result.maximum_drawdown == pytest.approx(-0.1)


def test_short_history_boundary():
    result = calculate_performance(portfolio(["2023-01-01", "2024-01-01"], [100, 100]))
    assert result.elapsed_calendar_days == 365
    assert result.short_history is False
    assert result.annualized_return == 0


@pytest.mark.parametrize("values", [[100], []])
def test_rejects_insufficient_history(values):
    dates = ["2024-01-01"] if values else []
    with pytest.raises(ValueError, match="At least two"):
        calculate_performance(portfolio(dates, values))


@pytest.mark.parametrize("invalid", [None, np.nan, np.inf, -np.inf, 0, -1, True, "bad", 1j])
def test_rejects_invalid_values(invalid):
    source = portfolio(["2024-01-01", "2024-01-02"], [100, invalid])
    with pytest.raises(ValueError, match="finite positive numbers"):
        calculate_performance(source)


def test_rejects_invalid_date_order_duplicates_and_missing_dates():
    for dates in (
        ["2024-01-02", "2024-01-01"],
        ["2024-01-01", "2024-01-01"],
        ["2024-01-01", None],
    ):
        source = pd.DataFrame(
            {"date": pd.to_datetime(dates, utc=True), "portfolio_value": [100, 101]}
        )
        with pytest.raises(ValueError, match="Valuation dates"):
            calculate_performance(source)


def test_rejects_naive_non_utc_and_non_midnight_dates():
    for dates in (
        pd.to_datetime(["2024-01-01", "2024-01-02"]),
        pd.to_datetime(["2024-01-01", "2024-01-02"], utc=True).tz_convert(
            "America/Toronto"
        ),
        pd.to_datetime(["2024-01-01 01:00", "2024-01-02 01:00"], utc=True),
    ):
        with pytest.raises(ValueError, match="Valuation dates"):
            calculate_performance(pd.DataFrame({"date": dates, "portfolio_value": [100, 101]}))


def test_rejects_missing_or_duplicate_columns():
    with pytest.raises(ValueError, match="Missing required columns"):
        calculate_performance(pd.DataFrame({"date": [1, 2]}))
    with pytest.raises(ValueError, match="columns must be unique"):
        calculate_performance(pd.DataFrame([[1, 2], [3, 4]], columns=["date", "date"]))


def test_extreme_values_fail_explicitly():
    with pytest.raises(ValueError, match="numeric range"):
        calculate_performance(portfolio(["2024-01-01", "2024-01-02"], [1e-300, 1e300]))
    with pytest.raises(ValueError, match="Annualized return"):
        calculate_performance(portfolio(["2024-01-01", "2024-01-02"], [1, 100]))


def test_it02_pipeline_output_is_accepted():
    source = pd.DataFrame(
        [
            {
                "date": pd.Timestamp(day, tz="UTC"),
                "symbol": symbol,
                "currency": "CAD",
                "close": close,
                "simple_return": np.nan,
            }
            for symbol, closes in (("XEQT.TO", [100, 102]), ("ZAG.TO", [100, 99]))
            for day, close in zip(["2024-01-02", "2024-01-03"], closes, strict=True)
        ]
    )
    aligned = build_aligned_asset_returns(
        source, start_date=date(2024, 1, 2), end_date=date(2024, 1, 3)
    )
    result = calculate_performance(build_portfolio_returns(aligned.data))
    assert result.total_return == pytest.approx(0.008)
    assert result.maximum_drawdown == 0


def monthly_portfolio(
    monthly_end_dates: list[str],
    monthly_values: list[float],
) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(monthly_end_dates, utc=True),
            "portfolio_value": monthly_values,
        }
    )


def test_calculates_monthly_and_annualized_volatility():
    source = monthly_portfolio(
        [
            "2023-12-29",
            "2024-01-31",
            "2024-02-29",
            "2024-03-29",
            "2024-04-30",
            "2024-05-31",
            "2024-06-28",
            "2024-07-31",
            "2024-08-30",
            "2024-09-30",
            "2024-10-31",
            "2024-11-29",
            "2024-12-31",
            "2025-01-31",
        ],
        [
            100.0,
            101.0,
            99.99,
            100.9899,
            99.979901,
            100.979700,
            99.969903,
            100.969602,
            99.959906,
            100.959505,
            99.949810,
            100.949310,
            99.939817,
            100.939418,
        ],
    )
    result = calculate_monthly_volatility(source)
    assert result.monthly_return_count >= 12
    assert result.monthly_returns.notna().all()
    assert result.monthly_volatility == pytest.approx(source["portfolio_value"].pct_change().dropna().std(ddof=1))
    assert result.annualized_volatility == pytest.approx(
        result.monthly_volatility * np.sqrt(12)
    )


def test_requires_twelve_monthly_returns():
    source = monthly_portfolio(
        [
            "2023-12-29",
            "2024-01-31",
            "2024-02-29",
            "2024-03-29",
            "2024-04-30",
            "2024-05-31",
            "2024-06-28",
            "2024-07-31",
            "2024-08-30",
            "2024-09-30",
            "2024-10-31",
            "2024-11-29",
        ],
        [100] * 12,
    )
    with pytest.raises(ValueError, match="At least 12"):
        calculate_monthly_volatility(source)


def test_constant_monthly_returns_have_zero_volatility():
    dates = [
            "2023-12-29",
            "2024-01-31",
            "2024-02-29",
            "2024-03-29",
            "2024-04-30",
            "2024-05-31",
            "2024-06-28",
            "2024-07-31",
            "2024-08-30",
            "2024-09-30",
            "2024-10-31",
            "2024-11-29",
            "2024-12-31",
            "2025-01-31",
        ]
    source = monthly_portfolio(dates, [100.0] * len(dates))
    result = calculate_monthly_volatility(source)
    assert result.monthly_volatility == pytest.approx(0.0, abs=1e-12)
    assert result.annualized_volatility == pytest.approx(0.0, abs=1e-12)


def test_rejects_missing_valuation_in_covered_month():
    source = monthly_portfolio(
        [
            "2023-12-29",
            "2024-01-31",
            "2024-02-29",
            "2024-03-29",
            "2024-05-31",
            "2024-06-28",
            "2024-07-31",
            "2024-08-30",
            "2024-09-30",
            "2024-10-31",
            "2024-11-29",
            "2024-12-31",
            "2025-01-31",
        ],
        [100] * 13,
    )
    with pytest.raises(ValueError, match="No valuation observed in fully covered month 2024-04"):
        calculate_monthly_volatility(source)


def test_rejects_stale_monthly_endpoint():
    source = monthly_portfolio(
        [
            "2023-12-29",
            "2024-01-31",
            "2024-02-23",
            "2024-03-29",
            "2024-04-30",
            "2024-05-31",
            "2024-06-28",
            "2024-07-31",
            "2024-08-30",
            "2024-09-30",
            "2024-10-31",
            "2024-11-29",
            "2024-12-31",
            "2025-01-31",
        ],
        [100] * 14,
    )
    with pytest.raises(ValueError, match="outside the permitted age"):
        calculate_monthly_volatility(source)


@pytest.mark.parametrize(
    "source",
    [
        pd.DataFrame({"date": [1, 2], "portfolio_value": [100, 101]}),
        pd.DataFrame(
            {
                "date": pd.to_datetime(["2024-01-01", "2024-01-02"], utc=True),
                "portfolio_value": [100, np.nan],
            }
        ),
        pd.DataFrame(
            {
                "date": pd.to_datetime(["2024-01-02", "2024-01-01"], utc=True),
                "portfolio_value": [100, 101],
            }
        ),
    ],
)
def test_rejects_invalid_monthly_volatility_input(source):
    with pytest.raises(ValueError):
        calculate_monthly_volatility(source)


def corra_for_months(values_by_month: dict[str, float]) -> pd.DataFrame:
    rows = []
    for month_text, annual_percent in values_by_month.items():
        month = pd.Timestamp(month_text, tz="UTC")
        month_start = month.normalize()
        month_end = month_start + pd.offsets.MonthEnd(0)
        for day in pd.date_range(month_start, month_end, freq="D"):
            if day.weekday() < 5:
                rows.append({"date": day, "corra": annual_percent})
    return pd.DataFrame(rows).sort_values("date", ignore_index=True)


def twelve_month_portfolio() -> pd.DataFrame:
    endpoints = [
        "2023-12-29",
        "2024-01-31",
        "2024-02-29",
        "2024-03-28",
        "2024-04-30",
        "2024-05-31",
        "2024-06-28",
        "2024-07-31",
        "2024-08-30",
        "2024-09-30",
        "2024-10-31",
        "2024-11-29",
        "2024-12-31",
    ]
    values = [100.0]
    for index in range(12):
        factor = 1.01 if index % 2 == 0 else 0.99
        values.append(values[-1] * factor)
    return pd.DataFrame(
        {"date": pd.to_datetime(endpoints, utc=True), "portfolio_value": values}
    )


def test_rolling_volatility_uses_full_consecutive_windows():
    dates = pd.date_range("2023-12-31", periods=14, freq="ME", tz="UTC")
    returns = [
        0.01, -0.02, 0.03, -0.01, 0.02, 0.04, -0.03,
        0.01, 0.02, -0.01, 0.03, -0.02, 0.05,
    ]
    values = [100.0]
    for monthly_return in returns:
        values.append(values[-1] * (1 + monthly_return))
    source = pd.DataFrame({"date": dates, "portfolio_value": values})
    original = source.copy(deep=True)

    result = calculate_rolling_volatility(source)

    assert result.start_date == dates[0]
    assert result.end_date == dates[-1]
    assert result.monthly_return_count == 13
    assert result.window_months == 12
    assert result.monthly_returns.tolist() == pytest.approx(returns)
    assert result.annualized_rolling_volatility.name == "annualized_rolling_volatility"
    assert result.annualized_rolling_volatility.index.tolist() == [
        pd.Timestamp("2024-12-01", tz="UTC"),
        pd.Timestamp("2025-01-01", tz="UTC"),
    ]
    assert result.annualized_rolling_volatility.tolist() == pytest.approx(
        [stdev(returns[:12]) * 12**0.5, stdev(returns[1:]) * 12**0.5]
    )
    pd.testing.assert_frame_equal(source, original)


def test_rolling_volatility_exact_minimum_and_zero_variation():
    source = twelve_month_portfolio()
    source["portfolio_value"] = 100.0
    result = calculate_rolling_volatility(source)

    assert result.monthly_return_count == 12
    assert len(result.annualized_rolling_volatility) == 1
    assert result.annualized_rolling_volatility.iloc[0] == 0.0


def test_rolling_volatility_rejects_insufficient_and_missing_months():
    source = twelve_month_portfolio()
    with pytest.raises(ValueError, match="At least 12"):
        calculate_rolling_volatility(source.iloc[:-1])
    with pytest.raises(ValueError, match="No valuation observed"):
        calculate_rolling_volatility(source.drop(index=5))


def test_rolling_volatility_rejects_stale_endpoint_and_invalid_input():
    source = twelve_month_portfolio()
    source.loc[5, "date"] = pd.Timestamp("2024-05-20", tz="UTC")
    with pytest.raises(ValueError, match="permitted age"):
        calculate_rolling_volatility(source)

    source = twelve_month_portfolio()
    source.loc[5, "portfolio_value"] = np.nan
    with pytest.raises(ValueError, match="finite positive numbers"):
        calculate_rolling_volatility(source)


def test_calculates_corra_monthly_sharpe():
    portfolio = twelve_month_portfolio()
    corra = corra_for_months(
        {month: 1.2 for month in [
            "2024-01-01",
            "2024-02-01",
            "2024-03-01",
            "2024-04-01",
            "2024-05-01",
            "2024-06-01",
            "2024-07-01",
            "2024-08-01",
            "2024-09-01",
            "2024-10-01",
            "2024-11-01",
            "2024-12-01",
            "2023-12-01",
        ]}
    )
    corra = corra.loc[corra["date"].ne(pd.Timestamp("2024-01-01", tz="UTC"))]
    result = calculate_sharpe_ratio(portfolio, corra)

    assert result.monthly_return_count == 12
    assert result.portfolio_monthly_returns.notna().all()
    assert result.corra_monthly_returns.notna().all()
    assert result.excess_monthly_returns.notna().all()
    accrual_dates = corra.loc[
        corra["date"].ge(pd.Timestamp("2023-12-29", tz="UTC"))
        & corra["date"].lt(pd.Timestamp("2024-01-31", tz="UTC")),
        "date",
    ].tolist()
    accrual_days = [
        (next_date - rate_date).days
        for rate_date, next_date in zip(
            accrual_dates,
            accrual_dates[1:] + [pd.Timestamp("2024-01-31", tz="UTC")],
            strict=True,
        )
    ]
    assert 3 in accrual_days
    assert 4 in accrual_days
    expected_first_corra_return = np.prod(
        [1 + 0.012 * days / 365 for days in accrual_days]
    ) - 1
    assert result.corra_monthly_returns.iloc[0] == pytest.approx(expected_first_corra_return)
    assert result.sharpe_ratio is not None
    assert result.sharpe_ratio == pytest.approx(
        result.excess_monthly_returns.mean()
        / result.excess_monthly_returns.std(ddof=1)
        * np.sqrt(12)
    )


def test_zero_excess_standard_deviation_returns_undefined_sharpe():
    endpoints = [
        "2023-12-29",
        "2024-01-31",
        "2024-02-29",
        "2024-03-28",
        "2024-04-30",
        "2024-05-31",
        "2024-06-28",
        "2024-07-31",
        "2024-08-30",
        "2024-09-30",
        "2024-10-31",
        "2024-11-29",
        "2024-12-31",
    ]
    portfolio = pd.DataFrame(
        {
            "date": pd.to_datetime(endpoints, utc=True),
            "portfolio_value": [100.0] * 13,
        }
    )
    corra = corra_for_months(
        {month: 1.0 for month in [
            "2024-01-01",
            "2024-02-01",
            "2024-03-01",
            "2024-04-01",
            "2024-05-01",
            "2024-06-01",
            "2024-07-01",
            "2024-08-01",
            "2024-09-01",
            "2024-10-01",
            "2024-11-01",
            "2024-12-01",
            "2023-12-01",
        ]}
    )
    corra["corra"] = corra["corra"] * 0.0
    result = calculate_sharpe_ratio(portfolio, corra)
    assert result.excess_monthly_returns.std(ddof=1) == pytest.approx(0.0, abs=1e-12)
    assert result.sharpe_ratio is None


def test_rejects_missing_corra_observation_at_period_start():
    portfolio = twelve_month_portfolio()
    corra = corra_for_months(
        {"2024-01-01": 1.2, "2024-03-01": 1.2}
    )
    with pytest.raises(ValueError, match="No CORRA observation on or before portfolio period start"):
        calculate_sharpe_ratio(portfolio, corra)


def test_rejects_corra_observation_gap_beyond_limit():
    portfolio = twelve_month_portfolio()
    corra = corra_for_months(
        {month: 1.2 for month in [
            "2023-12-01",
            "2024-01-01",
            "2024-02-01",
            "2024-03-01",
            "2024-04-01",
            "2024-05-01",
            "2024-06-01",
            "2024-07-01",
            "2024-08-01",
            "2024-09-01",
            "2024-10-01",
            "2024-11-01",
            "2024-12-01",
        ]}
    )
    corra = corra.loc[
        ~corra["date"].between(
            pd.Timestamp("2024-01-02", tz="UTC"),
            pd.Timestamp("2024-01-08", tz="UTC"),
        )
    ]
    with pytest.raises(ValueError, match="CORRA observation gap"):
        calculate_sharpe_ratio(portfolio, corra)


@pytest.mark.parametrize("maximum_gap", [0, -1, 1.5, True])
def test_rejects_invalid_maximum_corra_gap_days(maximum_gap):
    portfolio = twelve_month_portfolio()
    corra = corra_for_months({"2023-12-01": 1.2, "2024-01-01": 1.2})

    with pytest.raises(ValueError, match="maximum_corra_gap_days"):
        calculate_sharpe_ratio(
            portfolio,
            corra,
            maximum_corra_gap_days=maximum_gap,
        )


@pytest.mark.parametrize(
    "corra",
    [
        pd.DataFrame({"date": pd.to_datetime(["2024-01-31"], utc=True), "corra": [np.nan]}),
        pd.DataFrame({"date": pd.to_datetime(["2024-01-31"], utc=True), "corra": [-1.0]}),
        pd.DataFrame({"date": pd.to_datetime(["2024-01-31"], utc=True), "corra": [np.inf]}),
    ],
)
def test_rejects_invalid_corra_values(corra):
    portfolio = twelve_month_portfolio()
    with pytest.raises(ValueError, match="CORRA"):
        calculate_sharpe_ratio(portfolio, corra)


def test_applies_previous_corra_rate_over_missing_observation_holiday():
    endpoints = [
        "2021-08-31",
        "2021-09-30",
        "2021-10-29",
        "2021-11-30",
        "2021-12-31",
        "2022-01-31",
        "2022-02-28",
        "2022-03-31",
        "2022-04-29",
        "2022-05-31",
        "2022-06-30",
        "2022-07-29",
        "2022-08-31",
    ]
    portfolio = pd.DataFrame(
        {
            "date": pd.to_datetime(endpoints, utc=True),
            "portfolio_value": [100.0 * 1.01**index for index in range(len(endpoints))],
        }
    )
    corra = corra_for_months(
        {
            f"{year}-{month:02d}-01": 3.65
            for year, month in [
                (2021, 8), (2021, 9), (2021, 10), (2021, 11), (2021, 12),
                (2022, 1), (2022, 2), (2022, 3), (2022, 4), (2022, 5),
                (2022, 6), (2022, 7), (2022, 8),
            ]
        }
    )
    corra = corra.loc[corra["date"].ne(pd.Timestamp("2021-09-30", tz="UTC"))]

    result = calculate_sharpe_ratio(portfolio, corra)

    period_start = pd.Timestamp("2021-09-30", tz="UTC")
    period_end = pd.Timestamp("2021-10-29", tz="UTC")
    period_rates = corra.loc[
        corra["date"].le(period_start) & corra["date"].lt(period_end)
    ].tail(1)
    assert period_rates.iloc[0]["date"] == pd.Timestamp("2021-09-29", tz="UTC")
    assert (pd.Timestamp("2021-10-01", tz="UTC") - period_start).days == 1

    rate_dates = corra.loc[
        corra["date"].ge(pd.Timestamp("2021-09-29", tz="UTC"))
        & corra["date"].lt(period_end),
        "date",
    ].tolist()
    expected_factors = []
    for index, rate_date in enumerate(rate_dates):
        next_date = (
            rate_dates[index + 1]
            if index + 1 < len(rate_dates)
            else period_end
        )
        days = (min(next_date, period_end) - max(rate_date, period_start)).days
        if days > 0:
            expected_factors.append(1 + 0.0365 * days / 365)
    assert result.corra_monthly_returns.loc[pd.Timestamp("2021-10-01", tz="UTC")] == pytest.approx(
        np.prod(expected_factors) - 1
    )
