# IT-04 - Value at Risk

- **Status:** Validated by the owner on 2026-12-31
- **Objective:** Estimate one-month historical and simulation-based VaR for the reference portfolio.
- **Prerequisite:** IT-02 portfolio return/value series and approved IT-04 methodology.
- **Scope:** CAD 60/40 XEQT.TO / ZAG.TO portfolio, using the existing IT-02 valuation series.

## Approved methodology

The owner approved these choices before implementation:

- Use one-month returns derived from fully covered calendar months, following the
  endpoint-selection rules in `calculate_monthly_volatility`: at least 12 returns and
  no monthly endpoint more than five calendar days before month-end.
- Report 95% and 99% confidence levels by default. Other distinct levels strictly between
  zero and one may be passed to the functions.
- Calculate historical quantiles from simple monthly returns using NumPy's linearly
  interpolated `method="linear"` quantile.
- Simulate one-month log returns from a normal distribution whose mean and sample standard
  deviation (`ddof=1`) are estimated from the observed monthly log returns. Convert simulated
  log returns to simple returns using `expm1`.
- Generate 100,000 scenarios by default with random seed 42. Both values can be explicitly
  overridden.
- Use a non-negative loss convention: `loss_fraction = max(0, -return_quantile)`.
  Convert the fraction to CAD using the last observed portfolio value. The raw return
  quantile is retained in each estimate. A zero VaR therefore means that the selected
  quantile is a gain rather than a loss; it does not mean that risk is absent.

## Implementation

`calculate_historical_var` and `calculate_monte_carlo_var` are implemented in
[`var.py`](../../src/portfolio_risk/var.py). Both reuse the monthly return construction and
input validation in `calculate_monthly_volatility`; they do not modify the input DataFrame.
Each returns a `VaRResult` with the observed period, monthly-return count, portfolio value,
and a tuple of `VaREstimate` values. Monte Carlo results also record the scenario count, seed,
and fitted log-return parameters.

Example:

```python
import pandas as pd

from portfolio_risk.var import calculate_historical_var, calculate_monte_carlo_var

portfolio = pd.read_parquet("data/processed/it02_portfolio_returns.parquet")
historical = calculate_historical_var(portfolio)
simulation = calculate_monte_carlo_var(portfolio)

for estimate in historical.estimates:
    print(
        f"{estimate.confidence_level:.0%}: "
        f"{estimate.loss_fraction:.2%}, "
        f"${estimate.loss_amount:,.2f} CAD"
    )
```

## Validation

Synthetic tests in [`test_var.py`](../../tests/test_var.py) cover the historical lower-tail
quantile, linear interpolation, loss sign convention, CAD conversion, minimum history,
missing and stale monthly endpoints, invalid confidence levels, seeded Monte Carlo
reproducibility, fitted log-return parameters, zero variation, and invalid seeds or scenario
counts.

The local IT-02 Parquet may be read for an integration check, but is local market-derived data:
do not modify, stage, or commit it. Hosted CI must use synthetic test data only.

## Local integration results for owner review

The read-only run used the local IT-02 output with 1,741 valuations from 2020-01-02 through
2026-12-07 UTC. It produced 82 fully covered monthly returns. The final observed portfolio
value was CAD 173,736.64. VaR amounts below are estimates scaled from that final value:

| Method | Confidence | Loss fraction | Estimated CAD loss |
|---|---:|---:|---:|
| Historical | 95% | 3.6203% | $6,289.73 |
| Historical | 99% | 5.6683% | $9,847.84 |
| Monte Carlo (100,000 scenarios, seed 42) | 95% | 3.7572% | $6,527.60 |
| Monte Carlo (100,000 scenarios, seed 42) | 99% | 5.5269% | $9,602.33 |

The IT-02 Parquet SHA-256 was
`d25542f7c369e39f60285fdf423309597d9396cb99adab947f13431984981591` both before and after the
run, confirming that this integration check did not alter the input. These are historical
sample/model estimates for review, not forecasts.

On 2026-12-31, the owner reviewed and accepted these estimates and their stated limitations.

## Limitations

- Both methods rely on historical monthly observations; a limited history may not represent
  future conditions.
- The parametric simulation assumes normally distributed monthly log returns and constant
  fitted parameters. It may understate tail risk if the actual distribution has heavier tails
  or changing volatility.
- Quantiles depend on the selected horizon, confidence level, sample and interpolation rule.
- Monthly observations can hide intramonth losses; the portfolio series has multi-day observed
  valuation intervals and does not establish complete exchange-session coverage.
- VaR does not describe the magnitude of losses beyond its threshold. It is not a guaranteed
  maximum loss, forecast, or investment advice.
- The CAD amount scales the estimated return threshold by the final observed portfolio value;
  it is not an estimate of a future portfolio balance.

## Acceptance criteria

- [x] Input data, methods, horizon, confidence levels, quantile method and sign convention are
  explicit.
- [x] Monte Carlo scenarios are reproducible from the recorded seed and scenario count.
- [x] Synthetic tests cover calculations, conventions, and relevant invalid or insufficient
  inputs.
- [x] Local integration results and limitations reviewed and accepted by the owner.
