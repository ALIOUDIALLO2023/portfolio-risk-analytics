# TICKET-IT02-003 - Validate reproducibility, CI and IT-02 handoff

- **Iteration:** IT-02
- **Priority:** High
- **Status:** Validated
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

- [x] Local integration results match the approved input validation rules and identify their exact source snapshot.
- [x] Portfolio returns and values reconcile to the independently verified synthetic cases.
- [x] Output format, schema, generation steps, period, observations and exclusions are documented.
- [x] Hosted GitHub Actions run confirms the synthetic tests pass on a relevant push without market-data access.
- [x] Generated data and secrets are not committed or transmitted by CI.
- [x] Residual limitations and IT-03 prerequisites are recorded; no unverified result is called validated.

## Planned validation

- Execute the documented local workflow against the assessed local input and retain a concise validation report.
- Run the same synthetic tests locally and confirm the hosted CI workflow uses only repository code and synthetic fixtures.
- Review repository status to ensure generated data and local credentials remain excluded.

## Expected deliverables

- Reproducible IT-02 output instructions and validation report.
- A focused GitHub Actions workflow for the automated synthetic tests.
- Documented IT-03 handoff and limitations.

## Implementation and validation result

Implemented after TICKET-IT02-001 and TICKET-IT02-002.

- Added `scripts/build_portfolio_output.py` to read the sibling Project 1 Parquet, identify its SHA-256, run the approved validation and return workflow, and write a local Parquet output. It does not modify the source and refuses to overwrite it. Repository-local output is restricted to the Git-ignored `data/processed/` folder.
- Added the schema, source snapshot, local validation results, reproducibility steps, limitations and IT-03 handoff in [the IT-02 validation report](../validation/IT-02_validation.md).
- Added `.github/workflows/tests.yml` for Python 3.12 synthetic tests on relevant pushes and pull requests. The workflow has read-only repository permissions and contains no local-data fetch, access or upload step.
- The local source hash matched the previously assessed snapshot before and after the read-only integration. Validation selected 1,741 observations for each asset, excluded 13,928 unrelated-symbol rows and zero out-of-period rows, and produced a local 1,741-row output with 1,740 portfolio returns.
- `python -m pytest -q` passed all 33 tests under the configured Python 3.12.5 environment. The output Parquet was read back to verify its schema and row count; the output path was confirmed Git-ignored. A write to a non-ignored repository folder was rejected.
- Hosted GitHub Actions run [50516639119](https://github.com/ALIOUDIALLO2023/portfolio-risk-analytics/actions/runs/50516639119) succeeded on commit `60ee8f0`. It installed the declared dependencies and passed the synthetic test suite. The workflow uses Node.js 24-compatible action releases.

## Risks

The source dataset is local and is not part of the Project 2 repository. Hosted CI remains independent of it; local integration evidence does not imply that CI ran on the market dataset.
