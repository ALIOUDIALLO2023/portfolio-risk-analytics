import numpy as np
import pandas as pd
import pytest

from portfolio_risk.stress import (
    calculate_exposure_summary,
    calculate_stress_scenario,
)


def portfolio(values: list[float] | None = None) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-01", "2024-02-01"], utc=True),
            "portfolio_value": values or [100_000.0, 110_000.0],
        }
    )


def test_exposure_summary_uses_approved_asset_classes_and_weights():
    source = portfolio()
    original = source.copy(deep=True)

    result = calculate_exposure_summary(source)

    assert result.as_of_date == source["date"].iloc[-1]
    assert result.portfolio_value == 110_000
    assert result.currency == "CAD"
    assert [(item.symbol, item.asset_class, item.weight) for item in result.asset_exposures] == [
        ("XEQT.TO", "equity", 0.60),
        ("ZAG.TO", "fixed_income", 0.40),
    ]
    assert [item.amount for item in result.asset_exposures] == pytest.approx(
        [66_000, 44_000]
    )
    assert sum(item.weight for item in result.asset_exposures) == pytest.approx(1.0)
    assert sum(item.amount for item in result.asset_exposures) == pytest.approx(
        result.portfolio_value
    )
    assert result.sector_exposure_available is False
    assert result.underlying_currency_exposure_available is False
    assert result.interest_rate_sensitivity_available is False
    pd.testing.assert_frame_equal(source, original)


@pytest.mark.parametrize(
    ("shocks", "expected_return", "expected_value"),
    [
        ({"XEQT.TO": -0.20, "ZAG.TO": 0.0}, -0.12, 96_800),
        ({"XEQT.TO": 0.0, "ZAG.TO": -0.05}, -0.02, 107_800),
        ({"XEQT.TO": -0.20, "ZAG.TO": -0.05}, -0.14, 94_600),
    ],
)
def test_stress_scenario_applies_weighted_direct_shocks(
    shocks, expected_return, expected_value
):
    source = portfolio(values=[100_000.0, 110_000.0])
    original = source.copy(deep=True)

    result = calculate_stress_scenario(
        source, scenario_name="  combined stress  ", asset_shocks=shocks
    )

    assert result.scenario_name == "combined stress"
    assert result.as_of_date == source["date"].iloc[-1]
    assert result.portfolio_value == 110_000
    assert result.portfolio_return == pytest.approx(expected_return)
    assert result.loss_fraction == pytest.approx(-expected_return)
    assert result.loss_amount == pytest.approx(-expected_return * 110_000)
    assert result.stressed_value == pytest.approx(expected_value)
    assert [item.symbol for item in result.asset_impacts] == ["XEQT.TO", "ZAG.TO"]
    assert sum(item.pnl_amount for item in result.asset_impacts) == pytest.approx(
        result.stressed_value - result.portfolio_value
    )
    pd.testing.assert_frame_equal(source, original)


def test_stress_scenario_gain_has_zero_loss_and_full_loss_is_supported():
    gain = calculate_stress_scenario(
        portfolio(),
        scenario_name="gain",
        asset_shocks={"XEQT.TO": 0.10, "ZAG.TO": 0.05},
    )
    wipeout = calculate_stress_scenario(
        portfolio(),
        scenario_name="wipeout",
        asset_shocks={"XEQT.TO": -1.0, "ZAG.TO": -1.0},
    )

    assert gain.portfolio_return == pytest.approx(0.08)
    assert gain.loss_fraction == 0
    assert gain.loss_amount == 0
    assert wipeout.portfolio_return == pytest.approx(-1.0)
    assert wipeout.loss_fraction == 1.0
    assert wipeout.stressed_value == pytest.approx(0)


@pytest.mark.parametrize(
    "shocks",
    [
        {"XEQT.TO": -0.2},
        {"XEQT.TO": -0.2, "ZAG.TO": 0.0, "OTHER": 0.1},
        {"XEQT.TO": -0.2, "ZAG.TO": np.nan},
        {"XEQT.TO": -0.2, "ZAG.TO": np.inf},
        {"XEQT.TO": -0.2, "ZAG.TO": -1.01},
        {"XEQT.TO": -0.2, "ZAG.TO": True},
        {"XEQT.TO": -0.2, "ZAG.TO": "0.1"},
    ],
)
def test_stress_scenario_rejects_invalid_shocks(shocks):
    with pytest.raises(ValueError, match="asset_shocks|Shock for"):
        calculate_stress_scenario(portfolio(), scenario_name="invalid", asset_shocks=shocks)


@pytest.mark.parametrize("scenario_name", ["", " ", None])
def test_stress_scenario_rejects_empty_name(scenario_name):
    with pytest.raises(ValueError, match="scenario_name"):
        calculate_stress_scenario(
            portfolio(),
            scenario_name=scenario_name,
            asset_shocks={"XEQT.TO": -0.2, "ZAG.TO": -0.05},
        )
