# TICKET-IT03-003 - Monthly observed volatility

- **Iteration:** IT-03
- **Priority:** High
- **Status:** Validated - implementation and review complete
- **Dependencies:** IT03-001 monthly-volatility decisions and the validated IT-02 portfolio series

## Objective

Calculate annualized volatility from observed portfolio-value endpoints on fully covered calendar months, without filling missing observations or treating unequal historical intervals as daily sessions.

## Scope

- Use the first and last observed UTC valuation dates as inclusive analysis bounds.
- Treat a month as eligible only when both its calendar month boundaries are within the bounds.
- For every eligible month, use the last observed valuation in that month as the endpoint.
- Use the last observed valuation in the immediately preceding month as the starting endpoint.
- Require both endpoints and reject a required month without an observation.
- Require each endpoint to be no more than five calendar days before its month-end.
- Require at least 12 eligible monthly returns.
- Compute the sample standard deviation of simple monthly returns and annualize by `sqrt(12)`.
- Return the bounds, monthly return count, dated monthly-return series, monthly volatility and annualized volatility.
- Reject missing, duplicate or unordered UTC dates, missing or nonpositive values and invalid minimum or age parameters.

## Accepted decisions

- [x] Monthly endpoints are selected instead of spreading multi-day returns over assumed sessions.
- [x] January and December 2026 are excluded if they are partial under the recorded IT-02 bounds.
- [x] Twelve monthly returns are the implementation minimum.
- [x] The endpoint-age safeguard is five calendar days.
- [x] Annualization uses sample monthly standard deviation multiplied by `sqrt(12)`.
- [x] Missing or stale required observations fail explicitly.

## Acceptance criteria

- [x] Synthetic tests verify monthly returns, sample standard deviation, annualization and zero volatility.
- [x] Missing and stale endpoints, insufficient history and invalid inputs fail visibly.
- [x] The result reconciles with an independently calculated pandas or standard-library example.
- [x] Local IT-02 integration is read-only and reports no source or derived-file modification.
- [x] Documentation explains the approximation, calendar coverage and exchange-session limitation.
- [x] Results were reviewed with the project owner and accepted before validation.

## Implementation and validation

- Added `calculate_monthly_volatility` to [performance.py](../../src/portfolio_risk/performance.py).
- Synthetic coverage is in [test_performance.py](../../tests/test_performance.py).
- A local read-only integration on `data/processed/it02_portfolio_returns.parquet` produced 82 complete monthly returns, approximately 2.71502484% monthly sample volatility and approximately 9.40512193% annualized volatility.
- The local derived-file SHA-256 remained `d25542f7c369e39f60285fdf423309597d9396cb99adab947f13431984981591` before and after the calculation.
- These values describe only the monthly-endpoint convention and must not be interpreted as a certified annual risk statistic or future volatility forecast.

## Limitations

The method is sensitive to month-end availability, the five-day age safeguard and the number of observed months. Square-root scaling assumes sufficiently comparable variances and limited serial dependence. Monthly simple returns do not make the annual estimate the exact volatility of realized annual compounded returns. The IT-02 dates are not independently verified as a complete exchange calendar. Costs, spreads, slippage and taxes remain outside this analysis.
