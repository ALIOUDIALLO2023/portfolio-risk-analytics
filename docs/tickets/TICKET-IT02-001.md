# TICKET-IT02-001 - Build and test aligned asset returns

- **Iteration:** IT-02
- **Priority:** High
- **Status:** Validated
- **Dependencies:** IT-01 validated and merged to `main`

## Objective

Implement a validated, testable transformation from the approved local price input to aligned asset simple returns, following the IT-01 decisions.

## Scope

- Inspect the Project 1 input schema and available Python project conventions before selecting dependencies or module interfaces.
- Select XEQT.TO and ZAG.TO within the approved inclusive bounds and normalize aware timestamps to UTC before deriving date labels.
- Validate the required fields, CAD currency, unique symbol/date rows, finite positive closes, required boundaries and matching observed date sets.
- Recalculate returns from each asset's closes on the same consecutive aligned date endpoints; do not use or silently substitute the source `simple_return`.
- Treat the first included date as a starting valuation with no return. Preserve interval start/end dates and elapsed calendar days.
- Report actionable validation errors; do not fill prices, bridge detected gaps, or silently drop selected observations.
- Add synthetic unit tests for valid data, UTC conversion, duplicate and invalid rows, missing boundaries, different date sets, first observation and aligned interval calculations.

## Acceptance criteria

- [x] The chosen module interface, dependency set and input/output columns follow documented repository and data facts.
- [x] Valid aligned prices produce asset returns from identical endpoint dates, with the first return absent rather than set to zero.
- [x] Invalid, duplicated, non-CAD, missing-boundary or misaligned selected observations fail visibly and identify the problem.
- [x] Tests cover the ticket's valid and invalid examples without reading or committing the Project 1 dataset.
- [x] Results preserve the interval endpoint dates and elapsed calendar days required by the approved specification.

## Planned validation

- Compare the implementation with the approved synthetic examples in the [IT-01 alignment decision](../validation/IT-01_alignment_proposal.md).
- Run focused tests on synthetic data and verify errors for invalid selected data.
- Do not run portfolio-value calculations in this ticket.

## Expected deliverables

- A focused return-calculation module and synthetic unit tests in the existing `src/` and test structure, established after inspecting repository conventions.
- Test and review evidence recorded in this ticket.

## Validation result

Validated on December 18, 2026.

- Inspected the Project 1 Parquet schema and verified aware UTC timestamps, CAD currency, 1,741 selected observations per asset, matching bounds (January 2, 2020 through December 7, 2026), no duplicate selected dates and one missing source return on each first observation. The input SHA-256 was `418f0b61fd82967603d7158120dbdac6e8d416cc9e34f694e73c7c9796d906f1`.
- Implemented `src/portfolio_risk/asset_returns.py`, which validates selected observations, converts aware timestamps to UTC date labels, requires exact date-set and boundary matches, recalculates returns from closes on identical endpoints, and records interval endpoints, elapsed days and input diagnostics.
- Added a minimal Python project manifest using the already observed pandas/NumPy/pyarrow stack and pytest for tests. The project package was installed editable in the configured Python 3.12.5 environment; no additional package versions were needed.
- The focused synthetic test suite passed: 15 tests. Pylance reported no diagnostics in the calculation module; the test file still has a `reportMissingImports` warning for `portfolio_risk.asset_returns` because the current combined workspace does not resolve this nested project's `src` import path. Runtime imports and tests succeeded from the configured environment.
- Read-only integration against the identified local input returned 17,410 source rows, 3,482 selected output rows and 3,480 calculated asset returns. It reported 13,928 unrelated-symbol rows excluded, zero selected rows outside the requested period, 1,741 observations per asset, one missing source return per asset on January 2, 2020, and no non-finite source returns. Interval lengths were 1 day (2,742 intervals), 2 days (12), 3 days (618), 4 days (98) and 5 days (10).
- The integration output was inspected in memory only; neither the source dataset nor any generated market-data output was added to the repository.

## Risks

Equal observed date sets do not detect a date missing from both assets. Report elapsed calendar intervals and retain the IT-01 disclosure; do not claim a complete session calendar.
