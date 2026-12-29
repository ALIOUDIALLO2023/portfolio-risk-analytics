# TICKET-IT03-006 - Rolling monthly volatility

- **Iteration:** IT-03
- **Priority:** High
- **Status:** Validated - implementation and owner review complete
- **Dependencies:** Approved rolling methodology, IT03-003 monthly volatility and the IT-02 portfolio series

## Objective

Show how the simulated portfolio's observed volatility changes over time rather than
summarizing the entire history with a single value.

## Approved method

On December 25, 2026, the owner approved the following:

- Reuse the monthly returns and input checks from IT03-003. The eligible months are fully
  covered calendar months; each endpoint must be at most five calendar days before month-end.
- Use exactly 12 consecutive monthly returns per window, advancing one month at a time.
- Calculate the sample standard deviation (`ddof=1`) and multiply by `sqrt(12)` to annualize.
- Return no value for an incomplete initial window; fail explicitly if fewer than 12 monthly
  returns are available or if a required month or valid endpoint is missing.
- Label each result by the first UTC day of the last calendar month in its window, matching the
  labels of the existing monthly-return series. This label is not the actual valuation date.

## Implementation and evidence

- Added `calculate_rolling_volatility` and `RollingVolatilityResult` in
  [performance.py](../../src/portfolio_risk/performance.py).
- Synthetic tests in [test_performance.py](../../tests/test_performance.py) verify two
  overlapping windows against Python's `statistics.stdev`, the exact 12-return minimum,
  zero volatility, missing months, stale endpoints and input preservation.
- On the local IT-02 output, 82 monthly returns produced 71 rolling windows. The first result,
  labelled January 2021, was approximately 14.7974% annualized; the last, labelled November
  2026, was approximately 7.2424%. These are sample-specific observations, not predictions.
- All 71 values were checked independently using `statistics.stdev`; the local IT-02 output
  remained unchanged with SHA-256
  `d25542f7c369e39f60285fdf423309597d9396cb99adab947f13431984981591`.
- The full project test suite passed: 77 tests.
- On December 28, 2026, the owner explicitly validated the reported results and accepted the stated limitations.

## Acceptance criteria

- [x] Method and inclusion approved by the owner before implementation.
- [x] Synthetic calculations and relevant invalid cases tested.
- [x] Local rolling series reproduced without modifying its input.
- [x] Results and limitations reviewed with the owner before validation.

## Limitations

Windows overlap and therefore are not independent. Monthly endpoint selection can conceal
intramonth changes; there is no independent exchange-calendar verification. Annualization
using `sqrt(12)` relies on scaling assumptions and is not the exact volatility of compounded
annual returns. The simulated historical portfolio excludes costs, spreads, slippage and
taxes. This indicator is neither a forecast nor investment advice.
