# TICKET-IT01-001 - Assess source data and coverage

- **Iteration:** IT-01
- **Priority:** High
- **Status:** Validated
- **Dependencies:** Project 1 processed data and source documentation

## Objective

Identify and assess the data available for a reference portfolio using a reproducible diagnostic.

## Scope

- Identify the input file or table, schema, provenance, processing conventions, execution date and data snapshot identifier.
- Measure overall and per-asset coverage, currency, row counts, date-symbol duplicates, missing prices and missing returns.
- Verify whether missing returns occur on each asset's first observation and investigate exceptions.
- Compare dates for candidate assets, identify missing or different dates, and inspect gaps and return intervals rather than assuming equal row counts imply matching calendars.
- Review Project 1's adjusted-price and return calculation conventions and record relevant limitations.
- Record commands or procedures, results and anomalies; do not modify Project 1 data.

## Acceptance criteria

- [x] The diagnostic can be repeated against an identified input and its execution and data period are recorded.
- [x] The required schema and per-asset quality and coverage results are documented.
- [x] The position of missing returns and date differences are reported with counts and examples where applicable.
- [x] Price and return provenance and known limitations are recorded.
- [x] Anomalies and any unresolved issues are clearly reported rather than silently corrected.
- [x] Reconcile the 2020–2025 missing CAD weekdays against authoritative historical exchange calendars.

## Planned validation

- Manually reproduce the diagnostic and retain output or a concise evidence report.
- Check that per-asset counts reconcile with totals and inspect representative missing or misaligned dates.
- If an automated diagnostic is implemented, test it with small synthetic examples containing duplicates, gaps and missing values.

## Expected deliverables

- [Data assessment and reproduction procedure](../validation/IT-01_data_assessment.md).

## Validation result

Validated on December 11, 2026. The read-only diagnostic was rerun for the identified input, and all 67 missing CAD weekdays in the observed 2020–2026 range were reconciled with published TMX holiday and closure information. See the assessment for dated evidence and residual limitations, including exceptional closures and the unverified cause of missing SPY and TLT prices.

## Risks

Local data can change between runs; a diagnostic describes only its identified input.
