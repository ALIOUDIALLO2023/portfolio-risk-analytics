# IT-01 - Portfolio definition and data assessment

- **Status:** Validated
- **Target duration:** To be agreed
- **Objective:** Define a hypothetical reference portfolio and assess whether Project 1 data supports its analysis.
- **Start date:** Not recorded; the source assessment was validated on December 11, 2026
- **End date:** December 14, 2026
- **Prerequisite:** Locally available Project 1 processed data and access to its documentation.

## Business objective

Establish a documented, reviewable foundation for portfolio calculations. The portfolio is a research example, not a recommendation to invest.

## Scope

### Included

- Identify the Project 1 output, its schema, provenance, coverage, and relevant price and return conventions.
- Reproduce and extend the initial data diagnostic, including date alignment and missing returns.
- Propose and obtain approval of the portfolio universe, currency, initial weights, analysis period, and rebalancing convention.
- Define how missing or misaligned observations will be handled in IT-02.
- Record decisions, evidence, limitations, and the iteration validation outcome.

### Excluded

- Implementing the portfolio return or simulated value series.
- VaR, stress tests, performance indicators, and Power BI implementation.
- Rebuilding the Project 1 ingestion pipeline or assuming a new refresh is required.
- Currency conversion unless explicitly added to the agreed scope.

## Inputs and assessment

The assessed input is `01_Pipeline_Donnees_Financieres/data/processed/market_indicators.parquet`. The diagnostic reported 17,410 rows, 10 assets, no missing `close` prices and no duplicate date-symbol groups. The one missing `simple_return` per asset occurs on its first observation. See the [data assessment](../validation/IT-01_data_assessment.md) for the input identifier, reproduction procedure, date alignment findings and limitations. These checks do not by themselves validate portfolio readiness.

The Project 1 asset configuration and source documentation are additional inputs. Record the input identification, observation period and diagnostic execution date so that results can be interpreted if the data is refreshed later.

## Planned deliverables

- A reproducible diagnostic procedure and an evidence-based data assessment.
- A documented portfolio proposal and approved conventions, including any unresolved limitations.
- Explicit alignment and missing-data rules for IT-02.
- An iteration validation report with evidence for each acceptance criterion.

## Tickets and dependencies

| Ticket | Objective | Depends on | Status |
|---|---|---|---|
| [TICKET-IT01-001](../tickets/TICKET-IT01-001.md) | Assess source data and coverage | Project 1 data | Validated |
| [TICKET-IT01-002](../tickets/TICKET-IT01-002.md) | Define and approve the reference portfolio | TICKET-IT01-001 | Validated |
| [TICKET-IT01-003](../tickets/TICKET-IT01-003.md) | Define data alignment and missing-data rules | TICKET-IT01-001, TICKET-IT01-002 | Validated |
| [TICKET-IT01-004](../tickets/TICKET-IT01-004.md) | Validate and close IT-01 | TICKET-IT01-001 to TICKET-IT01-003 | Validated |

## Acceptance criteria

- [x] The portfolio, its weights and their sum are documented and approved.
- [x] Coverage and anomalies for the chosen assets are measured, with diagnostic evidence.
- [x] Selection and alignment rules are explicit, with no implicit filling.
- [x] Price and return conventions, limitations and residual risks are documented.
- [x] Tickets are completed and the validation report links each criterion to its evidence.

## Risks and dependencies

- Market calendars or missing observations may cause returns to span different intervals.
- Adjusted prices and their suitability must be understood from the source and Project 1 implementation; they should not be assumed to provide perfect total returns.
- Mixing currencies requires an explicit conversion approach and suitable exchange-rate data.
- ETF holdings and sector classifications may require data not present in the input.
- Local source files can change; results are valid only for the identified data snapshot.

## Validation and handoff

The project owner approved IT-01 closure and accepted the summarized residual limitations on December 14, 2026. The [validation and handoff report](../validation/IT-01_validation.md) records the decision, evidence and remaining safeguards. IT-02 was subsequently validated; see its [validation report](../validation/IT-02_validation.md).
