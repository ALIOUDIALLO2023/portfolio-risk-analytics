# IT-05 - Exposures and stress tests

- **Status:** Validated by the owner on 2026-12-31
- **Objective:** Summarize supported top-level portfolio exposures and calculate explicit
  hypothetical stress scenarios.
- **Prerequisites:** Approved IT-01 portfolio conventions and IT-02 portfolio values.
- **Scope:** The CAD 60/40 XEQT.TO / ZAG.TO reference portfolio.

## Approved scope and assumptions

The owner approved the following methodology on 2026-12-31:

- Report the approved target allocation as 60% XEQT.TO, classified as diversified equity,
  and 40% ZAG.TO, classified as Canadian fixed income. Reconcile these weights to 100%.
- Use the final observed portfolio value and date as the notional exposure reference.
- Do not report sector-level or underlying-currency look-through exposure because the available
  portfolio input does not contain reliable, dated fund holdings.
- Do not calculate interest-rate sensitivity because suitable duration or price-sensitivity
  data is not available.
- Apply direct, one-period simple-return shocks to the two ETF positions without intra-scenario
  rebalancing. Apply each shock to the approved 60/40 target weights and calculate the
  portfolio return, positive CAD loss amount and stressed value from the final observed value.
- Use three educational scenarios: XEQT.TO -20% / ZAG.TO 0%; XEQT.TO 0% / ZAG.TO -5%;
  and XEQT.TO -20% / ZAG.TO -5%.
- These shocks are hypothetical examples, not forecasts, probabilities or investment advice.

## Implementation

[`stress.py`](../../src/portfolio_risk/stress.py) provides:

- `calculate_exposure_summary(portfolio)` to report notional CAD exposure by asset and
  approved top-level asset class.
- `calculate_stress_scenario(portfolio, scenario_name=..., asset_shocks=...)` to calculate
  weighted scenario contribution, portfolio return, non-negative loss fraction, CAD loss,
  and stressed value.

Both functions validate the portfolio through the IT-03 performance input checks and do not
modify the input. The stress function requires exactly one finite simple-return shock for each
of `XEQT.TO` and `ZAG.TO`; shocks cannot be below -100%.

Example:

```python
from portfolio_risk.stress import (
    calculate_exposure_summary,
    calculate_stress_scenario,
)

exposures = calculate_exposure_summary(portfolio)
scenario = calculate_stress_scenario(
    portfolio,
    scenario_name="combined_down_20_5",
    asset_shocks={"XEQT.TO": -0.20, "ZAG.TO": -0.05},
)
print(exposures.asset_exposures)
print(scenario.loss_fraction, scenario.loss_amount, scenario.stressed_value)
```

## Synthetic validation

[`test_stress.py`](../../tests/test_stress.py) checks exposure amounts and weights, all three
weighted stress formulas, gain and total-loss cases, input preservation, empty scenario names,
and missing, extra, non-finite, boolean, textual, or below-minus-100% shocks.

## Local integration results for owner review

The read-only integration used 1,741 IT-02 valuation rows from 2020-01-02 to 2026-12-07 UTC.
The final observed value was CAD 173,736.64:

| Exposure | Asset class | Weight | Notional CAD |
|---|---|---:|---:|
| XEQT.TO | Diversified equity | 60% | $104,241.98 |
| ZAG.TO | Canadian fixed income | 40% | $69,494.66 |
| **Total** | | **100%** | **$173,736.64** |

| Hypothetical scenario | Portfolio return | Estimated CAD loss | Stressed CAD value |
|---|---:|---:|---:|
| XEQT.TO -20%; ZAG.TO 0% | -12.00% | $20,848.40 | $152,888.24 |
| XEQT.TO 0%; ZAG.TO -5% | -2.00% | $3,474.73 | $170,261.91 |
| XEQT.TO -20%; ZAG.TO -5% | -14.00% | $24,323.13 | $149,413.51 |

The local IT-02 Parquet SHA-256 was
`d25542f7c369e39f60285fdf423309597d9396cb99adab947f13431984981591` both before and after
the run. This confirms that the local input was not modified by the integration check.

On 2026-12-31, the owner reviewed and accepted the exposure summary, hypothetical scenario
results, and stated limitations.

## Limitations

- The top-level asset-class labels follow the approved IT-01 descriptions; they do not reveal
  the detailed fund holdings or exact underlying exposures.
- XEQT.TO may contain foreign-currency and sector exposures, but their amounts are unavailable
  without dated holdings and a documented look-through method.
- ZAG.TO price response to interest-rate changes is not estimated; no duration or other
  appropriate sensitivity input was used.
- Stress shocks are direct, simple-return assumptions on ETF positions, not calibrated market
  relationships. The calculation is linear and omits correlations, nonlinear effects, costs,
  taxes, liquidity, rebalancing and path dependence.
- The starting weights and value are a hypothetical model portfolio, not an individual's
  holdings. Stress results are not forecasts, loss guarantees or investment advice.

## Acceptance criteria

- [x] Top-level classifications, source conventions and weight reconciliation are explicit.
- [x] Unsupported sector, underlying-currency and interest-rate measures are marked unavailable.
- [x] Scenarios specify shocks, affected assets, calculation method and assumptions.
- [x] Synthetic tests verify arithmetic, conventions and invalid inputs.
- [x] Local results and limitations reviewed and accepted by the owner.
