# IT-03 - Performance and risk indicators

- **Status:** In progress - owner review complete; hosted CI and handoff pending
- **Objective:** Explain and measure the historical performance and risk of the simulated reference portfolio.
- **Prerequisite:** IT-02 validated and merged to `main`.
- **Decision status:** Return, drawdown, monthly volatility, CORRA Sharpe and rolling-volatility conventions have been selected and implemented; the indicator tickets and overall methodology are validated.

## Business objective

Use the IT-02 portfolio series to answer how the simulated portfolio evolved, how its returns varied and how far its value fell from earlier peaks. Communicate what the results do and do not support. This educational analysis is not investment advice or a forecast.

## Starting point

The [IT-02 validation report](../validation/IT-02_validation.md) describes the source snapshot and the local output: 1,741 observed valuation dates and 1,740 interval returns. The first valuation is CAD 100,000 and has no return. Intervals in that snapshot span one to five calendar days. Neither matching dates nor elapsed calendar days establish complete exchange-session coverage.

Reuse the validated 60% XEQT.TO / 40% ZAG.TO portfolio, existing date and interval conventions, and local-data safeguards. Do not change the composition or rebalancing rules as part of this iteration.

## Intended scope

- Cumulative and annualized return, with an explicit period and annualization method.
- Volatility and its annualization, with explicit handling of the observed multi-day intervals.
- Drawdown and maximum drawdown based on the observed value series.
- Sharpe ratio only if an appropriate CAD risk-free source and compatible return, frequency and annualization conventions are justified and available.
- Rolling volatility using the approved 12-month method.
- Synthetic examples and tests, local reproducibility, interpretation and limitations.

VaR belongs to IT-04. Power BI implementation and changes to the source dataset are outside this iteration.

## Decisions required before implementation

The [methodology proposal and synthetic examples](../validation/IT-03_methodology_proposal.md) provide a starting point for this review.

1. **Returns:** on December 20, 2026, the owner selected total return from first and last values and CAGR using elapsed calendar days and 365.25 days per year. The initial implementation requires at least two valid observations and flags histories shorter than 365 calendar days; see the [methodology proposal](../validation/IT-03_methodology_proposal.md) for the recommended input treatment.
2. **Volatility:** on December 20, 2026, the owner selected monthly endpoints and calendar months fully within the inclusive first and last observed UTC valuation dates, requiring the preceding endpoint, at least 12 monthly returns and explicit errors for missing required months or insufficient history. Each endpoint must be at most five calendar days before its month-end; invalid dates or values must be rejected explicitly. Annualization uses sample monthly standard deviation times `sqrt(12)` with limitations disclosed; identical returns give valid zero volatility. The implemented interface is documented in [TICKET-IT03-003](../tickets/TICKET-IT03-003.md). The [methodology proposal](../validation/IT-03_methodology_proposal.md) compares alternatives and documents assumptions and sampling limitations. An observed date gap is not by itself a verified market calendar.
3. **Drawdown:** on December 20, 2026, the owner selected signed nonpositive drawdowns from the observed running peak, including the initial value, and maximum drawdown as the most negative observation. The initial implementation preserves the full series without selecting dates for tied extrema and requires the same valid inputs as returns. Observed valuations cannot reveal unobserved intrainterval troughs.
4. **Sharpe:** on December 21, 2026, the owner selected the Bank of Canada CORRA series `AVG.INTWO` and approved monthly excess returns, ACT/365 accrual between published observations, sample standard deviation and `sqrt(12)` annualization. The local result and data limitations are recorded in [TICKET-IT03-004](../tickets/TICKET-IT03-004.md), validated by the owner on December 28, 2026. The US DGS10 rate is not automatically suitable, and CAGR minus an arbitrary rate is not the standard Sharpe calculation.
5. **Rolling volatility:** on December 25, 2026, the owner selected 12 consecutive monthly returns per window, sample standard deviation and `sqrt(12)` annualization. The method reuses the monthly endpoint checks, reports only full windows and explicitly rejects missing required months. See [TICKET-IT03-006](../tickets/TICKET-IT03-006.md), validated by the owner on December 28, 2026.

The approved methods and their implementation are documented in the tickets and methodology proposal. Implementation does not itself constitute owner validation: review the local results before closing the applicable tickets.

## Proposed work and dependencies

These are local tickets and planning proposals, not existing GitHub issues. The sequence and scope can change after the methodology review.

| Ticket | Objective | Depends on | Status |
|---|---|---|---|
| [TICKET-IT03-001](../tickets/TICKET-IT03-001.md) | Explain indicators and obtain approval of methodology and scope | IT-02 | Validated |
| [TICKET-IT03-002](../tickets/TICKET-IT03-002.md) | Implement and test return and drawdown measures | Relevant IT03-001 method choices | Validated |
| [TICKET-IT03-003](../tickets/TICKET-IT03-003.md) | Implement and test monthly volatility | IT03-001 volatility decisions | Validated |
| [TICKET-IT03-004](../tickets/TICKET-IT03-004.md) | Assess CORRA and implement the Sharpe ratio | IT03-001; approved CORRA conventions | Validated |
| [TICKET-IT03-006](../tickets/TICKET-IT03-006.md) | Implement and test rolling monthly volatility | IT03-001; IT03-003; approved rolling-volatility conventions | Validated |
| [TICKET-IT03-005](../tickets/TICKET-IT03-005.md) | Validate reproducibility, interpret results and prepare handoff | Applicable implementation tickets, including IT03-006 | In progress - CI and handoff pending |

## Acceptance criteria

- [ ] The owner has reviewed the indicators, methods, assumptions and scope; open decisions and any scope change are explicit.
- [ ] Implemented measures follow approved formulas, periods, conventions and input validation, including the treatment of unequal intervals.
- [ ] Sharpe is computed only with a documented, appropriate and available CAD risk-free source; any deferral changes the scope and exit criteria only with owner approval.
- [ ] Independent synthetic examples and tests cover expected results and cases where measures are undefined or inputs invalid.
- [ ] Local results identify their source snapshot and period, reconcile with the IT-02 series, and document reproduction and interpretation.
- [ ] Data-independent tests run in CI without uploading, downloading or requiring the local market data; relevant limitations remain visible.

## Risks and interpretation

- The IT-02 series is simulated and excludes costs, spreads, slippage and taxes; provider-adjusted prices may be revised and are not independently verified total returns.
- Equal observed dates do not guarantee complete exchange-session coverage. Mixed interval lengths affect volatility, rolling windows and Sharpe interpretation.
- Results describe an identified historical sample, not future performance. The source and derived market data remain local and untracked unless separately approved.
- Record any unresolved issue as a limitation or blocker, not as a validated result.
