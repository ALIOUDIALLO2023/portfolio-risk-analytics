import numpy as np
import pandas as pd
import pytest

from portfolio_risk.var import calculate_historical_var, calculate_monte_carlo_var


def monthly_portfolio(returns: list[float]) -> pd.DataFrame:
    dates = pd.date_range(
        "2020-12-31", periods=len(returns) + 1, freq="ME", tz="UTC"
    )
    values = [100_000.0]
    for monthly_return in returns:
        values.append(values[-1] * (1 + monthly_return))
    return pd.DataFrame({"date": dates, "portfolio_value": values})


def test_historical_var_uses_lower_tail_and_linear_quantiles():
    returns = [
        -0.12,
        -0.10,
        -0.04,
        -0.02,
        -0.01,
        0.01,
        0.02,
        0.03,
        0.04,
        0.05,
        0.06,
        0.08,
    ]
    source = monthly_portfolio(returns)
    original = source.copy(deep=True)

    result = calculate_historical_var(source)

    assert result.method == "historical"
    assert result.monthly_return_count == 12
    assert result.start_date == source["date"].iloc[0]
    assert result.end_date == source["date"].iloc[-1]
    assert result.portfolio_value == source["portfolio_value"].iloc[-1]
    assert [estimate.confidence_level for estimate in result.estimates] == [0.95, 0.99]
    for estimate in result.estimates:
        quantile = np.quantile(returns, 1 - estimate.confidence_level, method="linear")
        assert estimate.return_quantile == pytest.approx(quantile)
        assert estimate.loss_fraction == pytest.approx(max(0.0, -quantile))
        assert estimate.loss_amount == pytest.approx(
            estimate.loss_fraction * result.portfolio_value
        )
    pd.testing.assert_frame_equal(source, original)


def test_historical_var_floors_gain_quantile_at_zero_loss():
    result = calculate_historical_var(monthly_portfolio([0.01] * 12))

    assert all(estimate.return_quantile > 0 for estimate in result.estimates)
    assert all(estimate.loss_fraction == 0 for estimate in result.estimates)
    assert all(estimate.loss_amount == 0 for estimate in result.estimates)


def test_historical_var_rejects_insufficient_history_and_missing_months():
    source = monthly_portfolio([0.01, -0.01] * 6)
    with pytest.raises(ValueError, match="At least 12"):
        calculate_historical_var(source.iloc[:-1])
    with pytest.raises(ValueError, match="No valuation observed"):
        calculate_historical_var(source.drop(index=5))


def test_historical_var_rejects_stale_monthly_endpoint():
    source = monthly_portfolio([0.01, -0.01] * 6)
    source.loc[5, "date"] = pd.Timestamp("2021-05-20", tz="UTC")

    with pytest.raises(ValueError, match="permitted age"):
        calculate_historical_var(source)


@pytest.mark.parametrize(
    "levels",
    [(), (0,), (1,), (-0.1,), (True,), (np.nan,), (0.95, 0.95), "0.95"],
)
def test_historical_var_rejects_invalid_confidence_levels(levels):
    with pytest.raises(ValueError, match="confidence"):
        calculate_historical_var(
            monthly_portfolio([0.01, -0.01] * 6), confidence_levels=levels
        )


def test_monte_carlo_var_is_seeded_and_matches_lognormal_simulation():
    returns = [
        -0.12,
        -0.10,
        -0.04,
        -0.02,
        -0.01,
        0.01,
        0.02,
        0.03,
        0.04,
        0.05,
        0.06,
        0.08,
    ]
    source = monthly_portfolio(returns)
    original = source.copy(deep=True)
    scenario_count = 20_000
    random_seed = 123

    result = calculate_monte_carlo_var(
        source, scenario_count=scenario_count, random_seed=random_seed
    )
    repeated = calculate_monte_carlo_var(
        source, scenario_count=scenario_count, random_seed=random_seed
    )

    log_returns = np.log1p(returns)
    expected_mean = log_returns.mean()
    expected_std = log_returns.std(ddof=1)
    expected_rng = np.random.default_rng(random_seed)
    expected_returns = np.expm1(
        expected_rng.normal(expected_mean, expected_std, size=scenario_count)
    )

    assert result.method == "monte_carlo_lognormal"
    assert result.scenario_count == scenario_count
    assert result.random_seed == random_seed
    assert result.log_return_mean == pytest.approx(expected_mean)
    assert result.log_return_sample_std == pytest.approx(expected_std)
    assert [estimate.return_quantile for estimate in result.estimates] == pytest.approx(
        [estimate.return_quantile for estimate in repeated.estimates]
    )
    for estimate in result.estimates:
        expected_quantile = np.quantile(
            expected_returns, 1 - estimate.confidence_level, method="linear"
        )
        assert estimate.return_quantile == pytest.approx(expected_quantile)
        assert estimate.loss_fraction == pytest.approx(max(0.0, -expected_quantile))
        assert estimate.loss_amount == pytest.approx(
            estimate.loss_fraction * result.portfolio_value
        )
    pd.testing.assert_frame_equal(source, original)


def test_monte_carlo_var_handles_zero_variation():
    result = calculate_monte_carlo_var(
        monthly_portfolio([0.01] * 12), scenario_count=100, random_seed=7
    )

    assert result.log_return_sample_std == pytest.approx(0, abs=1e-16)
    assert all(estimate.loss_fraction == 0 for estimate in result.estimates)


@pytest.mark.parametrize("scenario_count", [0, -1, True, 1.5])
def test_monte_carlo_var_rejects_invalid_scenario_count(scenario_count):
    with pytest.raises(ValueError, match="scenario_count"):
        calculate_monte_carlo_var(
            monthly_portfolio([0.01, -0.01] * 6), scenario_count=scenario_count
        )


@pytest.mark.parametrize("random_seed", [-1, True, 1.5])
def test_monte_carlo_var_rejects_invalid_seed(random_seed):
    with pytest.raises(ValueError, match="random_seed"):
        calculate_monte_carlo_var(
            monthly_portfolio([0.01, -0.01] * 6), random_seed=random_seed
        )
