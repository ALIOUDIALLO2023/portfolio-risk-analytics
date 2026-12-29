# TICKET-IT03-002 - Return and observed drawdown calculations

- **Iteration:** IT-03
- **Priority:** High
- **Status:** Validated - implementation and owner review complete
- **Dependencies:** IT-02 output and the relevant return and drawdown choices in TICKET-IT03-001

## Objective

Calculate and validate cumulative return, annualized compounded return and observed drawdowns from the IT-02 portfolio series without changing the existing calculation pipeline.

## Scope and input contract

- Accept a pandas DataFrame with unique column names and at least `date` and `portfolio_value`, compatible with the IT-02 output. Do not mutate it.
- Require at least two observations; dates must be UTC-aware calendar-date timestamps at midnight, nonmissing, unique and strictly increasing. Values must be numeric, finite and strictly positive. Fail explicitly; do not silently sort, fill or drop data.
- Calculate total return from first and last values, annualized compounded return using elapsed calendar days and 365.25 days per year, and signed drawdowns based on the running observed peak including the initial valuation.
- Include observation count, actual bounds, elapsed days, a flag for histories shorter than 365 days, maximum signed drawdown and the full dated drawdown series. Return fractions, not percentages. Preserve all tied drawdowns without selecting peak or trough dates.
- Detect unsupported numeric ranges explicitly. Tests must use synthetic examples and exercise the existing IT-02 pipeline.

## Acceptance criteria

- [x] Synthetic tests verify total return, CAGR, observed drawdowns, ties, losses and short-history disclosure.
- [x] Insufficient, missing, non-finite, nonpositive, unordered or duplicate inputs and unsupported numeric ranges fail visibly.
- [x] The output reconciles with an IT-02-compatible synthetic example and the input remains unchanged.
- [x] Local integration and documentation describe the output period and limitations; no derived market data is committed.
- [x] Results are reviewed with the owner before the ticket is marked validated.

## Local implementation and validation

- Added `src/portfolio_risk/performance.py` and synthetic tests in `tests/test_performance.py`. The focused suite passed 20 tests; the complete local suite passed 53 tests.
- Read the existing local `data/processed/it02_portfolio_returns.parquet` without writing it. Its SHA-256 before and after the calculation was `d25542f7c369e39f60285fdf423309597d9396cb99adab947f13431984981591`. This identifies the derived file actually assessed; the prior [IT-02 report](../validation/IT-02_validation.md) identifies its upstream source snapshot.
- The observed file contains 1,741 valuations from January 2, 2020 through December 7, 2026, spanning 2,531 calendar days. Total return was approximately **73.74%**, annualized compounded return **8.30%**, and maximum observed drawdown **-21.99%**. The short-history flag was false.
- Independently recalculating the first/last ratio, CAGR and minimum of value divided by cumulative maximum reconciled within `1e-12`. This is a local check, not a hosted CI run or a fresh certification of the upstream data.
- The output is educational, historical and simulated; costs, spreads, slippage and taxes are excluded. Results depend on the input snapshot and may change if the source is revised.
- On December 28, 2026, the owner explicitly validated the reported results and accepted the stated limitations.

## Limitations

The CAGR is an equivalent rate, not a constant realized annual return or forecast; short periods can be misleading. A drawdown only measures observed valuations, not unobserved intrainterval lows. The shared minimum of two observations and the short-history flag are conservative implementation recommendations, not new owner-approved financial conventions. Volatility and Sharpe are outside this ticket.
