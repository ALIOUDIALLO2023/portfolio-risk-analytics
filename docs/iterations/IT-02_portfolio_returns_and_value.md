# IT-02 - Portfolio returns and simulated value

- **Status:** Validated and merged to `main` (PR #11, merge commit `5f3cf73`)
- **Objective:** Build and verify a reproducible return and simulated value series for the IT-01 approved reference portfolio.
- **Prerequisite:** IT-01 validated and merged to `main`.
- **Scope:** XEQT.TO and ZAG.TO, CAD, January 2, 2020 through December 7, 2026 inclusive, under the approved IT-01 portfolio and alignment decisions.

## Business objective

Turn the approved portfolio and data-handling specifications into a traceable series of aligned asset returns, rebalanced portfolio returns and simulated portfolio values. This is an educational example, not investment advice.

## Approved inputs and decisions

- The [portfolio decision](../validation/IT-01_portfolio_proposal.md) sets target weights to 60% XEQT.TO and 40% ZAG.TO, an initial value of CAD 100,000, daily target-weight rebalancing at each included valuation close, and use of the provider-adjusted `close` prices without adding a separate distribution stream.
- The [alignment decision](../validation/IT-01_alignment_proposal.md) specifies UTC date labels, exact selected-date matching, validation and fail-fast behavior, no filling or implicit date dropping, recalculation from aligned close endpoints, and explicit reporting of calendar limitations.
- The [IT-01 validation report](../validation/IT-01_validation.md) accepts documented residual limitations for this educational scope. It does not claim complete exchange-session coverage or verified total returns.

## Scope

### Included

- Implement validated input selection and aligned asset simple returns from close prices.
- Apply the approved target weights to each interval return and compute the simulated value series from the initial valuation.
- Test calculations, invalid inputs, date alignment, error behavior, weight timing and value compounding using synthetic examples.
- Run a read-only integration validation against the identified local Project 1 input, record its identity and results, and document how to reproduce the output.
- Configure CI for the data-independent test suite; do not upload, commit or require the local Project 1 data in hosted CI.

### Excluded

- Performance/risk statistics such as volatility, drawdown, Sharpe ratio or VaR.
- Selecting a CAD risk-free rate, currency conversion, changing assets, weights, dates or rebalancing assumptions.
- Repairing or filling source data, adding an independent exchange calendar, or claiming complete session coverage.
- Committing the Project 1 dataset or generated portfolio output to the repository unless separately approved.
- Power BI model or dashboard implementation.

## Tickets and dependencies

| Ticket | Objective | Depends on | Status |
|---|---|---|---|
| [TICKET-IT02-001](../tickets/TICKET-IT02-001.md) | Build and test aligned asset returns | IT-01 | Validated |
| [TICKET-IT02-002](../tickets/TICKET-IT02-002.md) | Build and test rebalanced portfolio returns and values | TICKET-IT02-001 | Validated; Ask review complete |
| [TICKET-IT02-003](../tickets/TICKET-IT02-003.md) | Validate reproducibility, CI and IT-02 handoff | TICKET-IT02-001, TICKET-IT02-002 | Validated |

## Iteration acceptance criteria

- [x] Aligned asset returns use the approved selected assets, date bounds and same consecutive endpoints.
- [x] Portfolio returns and simulated values follow the approved 60/40 rebalancing and initial-value conventions.
- [x] Synthetic tests verify formulas, timing, compounding, invalid inputs and fail-fast alignment behavior.
- [x] Integration results identify the actual input snapshot, period, observation counts and any exclusions or errors.
- [x] The output format, schema, generation instructions and limitations are documented and reproducible.
- [x] CI runs the data-independent automated tests without requiring or exposing the local Project 1 dataset.

## Risks and dependencies

- The shared-missing-session limitation accepted in IT-01 remains: matching observed dates do not prove complete exchange-session coverage.
- Provider-adjusted prices may be revised and are not verified total returns.
- A changed local input must be re-identified and validated; previous diagnostics do not automatically apply.
- Daily rebalancing excludes transaction costs, spreads, slippage and investor taxes.
- The local source data is not part of this repository. Hosted CI must use synthetic fixtures and must not download or publish the data as a workaround.

## Validation and handoff

The [IT-02 validation report](../validation/IT-02_validation.md) records the implementation evidence, reproducibility and remaining limitations for the IT-03 handoff. The earlier [IT-01 validation report](../validation/IT-01_validation.md) remains authoritative for the portfolio and alignment decisions.
