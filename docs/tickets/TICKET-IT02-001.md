# TICKET-IT02-001 - Build and test aligned asset returns

- **Iteration:** IT-02
- **Priority:** High
- **Status:** In progress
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

- [ ] The chosen module interface, dependency set and input/output columns follow documented repository and data facts.
- [ ] Valid aligned prices produce asset returns from identical endpoint dates, with the first return absent rather than set to zero.
- [ ] Invalid, duplicated, non-CAD, missing-boundary or misaligned selected observations fail visibly and identify the problem.
- [ ] Tests cover the ticket's valid and invalid examples without reading or committing the Project 1 dataset.
- [ ] Results preserve the interval endpoint dates and elapsed calendar days required by the approved specification.

## Planned validation

- Compare the implementation with the approved synthetic examples in the [IT-01 alignment decision](../validation/IT-01_alignment_proposal.md).
- Run focused tests on synthetic data and verify errors for invalid selected data.
- Do not run portfolio-value calculations in this ticket.

## Expected deliverables

- A focused return-calculation module and synthetic unit tests in the existing `src/` and test structure, established after inspecting repository conventions.
- Test and review evidence recorded in this ticket.

## Validation result

Implementation has not yet started. The project currently has no tracked Python modules, test suite or Python dependency manifest in its Project 2 repository; inspect available Project 1 and editor tooling before introducing the smallest necessary setup.

## Risks

Equal observed date sets do not detect a date missing from both assets. Report elapsed calendar intervals and retain the IT-01 disclosure; do not claim a complete session calendar.
