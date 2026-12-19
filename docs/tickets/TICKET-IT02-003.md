# TICKET-IT02-003 - Validate reproducibility, CI and IT-02 handoff

- **Iteration:** IT-02
- **Priority:** High
- **Status:** Planned
- **Dependencies:** TICKET-IT02-001, TICKET-IT02-002

## Objective

Validate the complete return and value workflow, document reproducibility and limitations, and configure CI for the data-independent tests.

## Scope

- Run the implementation locally against the identified Project 1 input without modifying it.
- Recheck and record the actual input path, SHA-256, requested and observed bounds, selected row counts and validation outcomes.
- Choose and document a suitable generated output format and schema; keep generated market-derived output local and out of Git unless the owner approves otherwise.
- Document prerequisites and commands to reproduce the output, including explicit errors and exclusions.
- Add a GitHub Actions workflow to install declared project dependencies and run the synthetic automated test suite.
- Ensure CI does not require, fetch, expose or upload the local Project 1 dataset or derived market data.
- Record results, limitations, and the handoff to IT-03 without implementing risk metrics.

## Acceptance criteria

- [ ] Local integration results match the approved input validation rules and identify their exact source snapshot.
- [ ] Portfolio returns and values reconcile to the independently verified synthetic cases.
- [ ] Output format, schema, generation steps, period, observations and exclusions are documented.
- [ ] GitHub Actions runs the synthetic tests reproducibly on pull requests and relevant branch pushes without market-data access.
- [ ] Generated data and secrets are not committed or transmitted by CI.
- [ ] Residual limitations and IT-03 prerequisites are recorded; no unverified result is called validated.

## Planned validation

- Execute the documented local workflow against the assessed local input and retain a concise validation report.
- Run the same synthetic tests locally and confirm the hosted CI workflow uses only repository code and synthetic fixtures.
- Review repository status to ensure generated data and local credentials remain excluded.

## Expected deliverables

- Reproducible IT-02 output instructions and validation report.
- A focused GitHub Actions workflow for the automated synthetic tests.
- Documented IT-03 handoff and limitations.

## Validation result

Not started; depends on the calculation implementation and tests in TICKET-IT02-001 and TICKET-IT02-002.

## Risks

The source dataset is local and is not part of the Project 2 repository. Hosted CI must remain independent of it; local integration evidence must not imply that CI ran on the market dataset.
