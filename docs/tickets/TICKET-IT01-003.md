# TICKET-IT01-003 - Define alignment and missing-data rules

- **Iteration:** IT-01
- **Priority:** High
- **Status:** Validated
- **Dependencies:** TICKET-IT01-001, TICKET-IT01-002

## Objective

Define testable data-selection and alignment rules for the approved portfolio before implementing its returns.

## Scope

- Define the date and time-zone convention, analysis calendar and treatment of the first observation.
- Compare options for missing prices, returns and non-common dates; explicitly specify whether execution stops, observations are excluded or another justified treatment applies.
- Address returns spanning different intervals: define when returns must be recalculated from aligned prices or when such observations must be rejected.
- Specify how exclusions, data gaps and errors will be reported; do not silently fill or substitute values.
- Record the chosen approach, rejected alternatives and impact on the analysis period.

## Acceptance criteria

- [x] The selected date, calendar and missing-data rules are documented and approved.
- [x] The rules avoid combining returns representing incompatible intervals without an explicit, justified method.
- [x] Initial observations, missing dates and invalid data have observable handling and reporting requirements.
- [x] Examples illustrate the expected behavior for aligned dates, a missing trading date and a missing first return.
- [x] The IT-02 handoff states which tests and calculations must implement the rules.

## Planned validation

- Walk through small synthetic date-and-price examples manually, including different asset calendars and an internal gap.
- Compare the proposed treatment with anomalies observed in TICKET-IT01-001.

## Expected deliverables

- [Alignment and missing-data decision](../validation/IT-01_alignment_proposal.md), including examples, alternatives and the IT-02 handoff.

## Validation result

Validated on December 14, 2026. The project owner explicitly approved the written proposal in the project conversation. The [decision](../validation/IT-01_alignment_proposal.md) documents UTC dates, selection, missing data and interval rules, reporting, synthetic examples, alternatives and IT-02 test requirements. The examples were checked arithmetically and compared with the source assessment; the assessed date sets match, but shared missing sessions cannot be detected from those date sets alone. No implementation or portfolio calculations on project data were performed; IT-02 remains subject to IT-01 validation.

## Risks

Dropping dates after returns are calculated can combine different return intervals and distort portfolio results.
