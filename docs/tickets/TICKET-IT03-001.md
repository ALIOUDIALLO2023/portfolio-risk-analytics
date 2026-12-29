# TICKET-IT03-001 - Understand indicators and agree on methodology

- **Iteration:** IT-03
- **Priority:** High
- **Status:** Validated - methodology and scope approved
- **Dependencies:** IT-02 validated and merged to `main`

## Objective

Prepare a shared, reviewable understanding of portfolio performance and risk before implementing IT-03 indicators. Explain each measure in business terms, compare suitable methods and obtain explicit owner approval of the conventions and scope.

## Scope

- Explain cumulative return, annualized return, volatility, drawdown, maximum drawdown, Sharpe and the potential value of rolling volatility using small synthetic scenarios.
- For each measure, describe the question answered, required data, meaning and limitations.
- Compare possible annualization and volatility methods in light of IT-02's observed intervals of one to five calendar days. State assumptions and avoid inventing unobserved prices or assuming a complete market calendar.
- Identify how a suitable CAD risk-free source would be assessed, and distinguish a source being identified from it being validated and available for the relevant period.
- Propose a sign convention, data requirements and undefined-case behavior for each selected measure; document examples with independently checkable expected outcomes.
- Review the proposed tickets and dependencies with the owner, including whether rolling volatility is in scope and how an unavailable risk-free source affects Sharpe and the iteration exit criteria.

## Initial teaching examples

These examples illustrate concepts; they do not approve methods for the project.
The [methodology proposal](../validation/IT-03_methodology_proposal.md) expands them with candidate formulas, a comparison of volatility approaches, input requirements and open decisions.

| Measure | Synthetic scenario | Interpretation |
|---|---|---|
| Cumulative return | CAD 100,000 grows to CAD 110,000 | Total return is 10% over the full period, irrespective of how long it took. |
| Annualized return | CAD 100,000 grows to CAD 110,000 over exactly two years | Constant equivalent compounded rate is approximately 4.88% per year, not a promise of future returns. |
| Volatility | Two series have the same total return but one has larger swings between observations | The more variable series can have higher volatility; unequal interval durations complicate a comparison. |
| Drawdown | Value rises to CAD 110,000, then falls to CAD 99,000 | The value is 10% below that observed peak; an unobserved intrainterval low is not captured. |
| Sharpe | Excess returns have a positive average and a nonzero standard deviation | The ratio describes excess return per unit of variation under specified consistent conventions; it is undefined when the denominator is zero. |
| Rolling volatility | Volatility is recalculated over successive recent windows | It can show changing variability, but depends on the window, frequency and treatment of gaps. |

## Acceptance criteria

- [x] The owner has reviewed the purpose, examples and limitations of each indicator.
- [x] Formulas, frequencies, annualization, signs, input requirements and undefined cases are specified for each in-scope measure and approved by the owner.
- [x] Unequal interval lengths and the absence of independent exchange-calendar verification are accounted for in the chosen volatility and any rolling or Sharpe method.
- [x] Sharpe's CAD risk-free data requirements and availability are assessed; any deferral and its effect on IT-03 scope and exit criteria are explicitly approved.
- [x] Rolling volatility's inclusion or exclusion is decided; the proposed work and dependencies reflect the decision.
- [x] Independent examples provide expected outcomes for use in subsequent implementation tests.

## Planned validation

- Review and calculate the small examples independently of implementation.
- Compare at least the candidate volatility approaches and document when their assumptions do or do not hold for the existing data.
- Record the project owner's decisions and update the iteration plan before implementing the affected measures.

## Expected deliverables

- An approved methodology and scope decision with examples and residual limitations.
- Reviewed implementation tickets with testable acceptance criteria.

## Current state

A methodology and synthetic examples are documented in the proposal. Their numerical results have been independently checked using Python standard-library arithmetic; they are not results on market data. On December 20, 2026, the owner selected monthly endpoints, fully covered calendar months bounded by the first and last observed UTC dates, a 12-return minimum, sample standard deviation times `sqrt(12)` and explicit errors for missing months or insufficient history. The owner also selected a maximum endpoint age of five calendar days before month-end and explicit rejection of invalid dates or values for volatility, as well as CAGR using elapsed calendar days and 365.25 days per year and signed drawdowns from the running observed peak. The owner subsequently selected CORRA for Sharpe and approved the rolling-volatility inclusion and method. The indicator results and limitations were reviewed in their implementation tickets. On December 28, 2026, the owner requested a general review and validation of IT-03; the methodology and scope are accepted. Hosted CI evidence and final handoff are tracked separately in [TICKET-IT03-005](TICKET-IT03-005.md).
