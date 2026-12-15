# TICKET-IT01-002 - Define and approve the reference portfolio

- **Iteration:** IT-01
- **Priority:** High
- **Status:** Validated
- **Dependencies:** TICKET-IT01-001

## Objective

Agree on a transparent hypothetical portfolio suitable for the available data and the project's educational objective.

## Scope

- Propose an asset universe, base currency, initial weights, analysis period and starting value.
- Specify when rebalancing occurs and when weights apply to returns; distinguish fixed target weights from a buy-and-hold portfolio.
- Explain the selection, assumptions and trade-offs, including overlap between ETFs and individual holdings.
- Identify data dependencies and obtain the project owner's explicit approval before treating choices as final.
- Consider a CAD-only portfolio as an option, not as an already approved decision.

## Acceptance criteria

- [x] Selected symbols, asset names, currencies and initial weights are listed; weights sum to 100% within a documented tolerance.
- [x] The analysis period, base currency, starting value, rebalancing frequency and weight timing are explicit.
- [x] Assumptions about transaction costs, taxes, distributions and short positions are documented.
- [x] The diagnostic supports the proposed universe and any data gaps or risks are recorded.
- [x] Approval or outstanding decisions are recorded; a proposal is not presented as approved.

## Planned validation

- Independently check the weight total and compare the selected period and assets with the source diagnostic.
- Review the written portfolio conventions with the project owner.

## Expected deliverables

- [Portfolio proposal and decision record](../validation/IT-01_portfolio_proposal.md), including approved choices and decision date.

## Validation result

Validated on December 14, 2026. The project owner explicitly approved the summarized portfolio and conventions in the project conversation. The [decision record](../validation/IT-01_portfolio_proposal.md) documents the 60% and 40% weights, their 100% total and tolerance; the period, currency, initial value, rebalancing and timing; and the assumptions and residual risks. The [source assessment](../validation/IT-01_data_assessment.md) supports the chosen assets and records limitations; the input SHA-256 was rechecked on December 14 and matched the assessed snapshot. The alignment and missing-data rules were subsequently approved in [IT01-003](TICKET-IT01-003.md).

## Risks

Portfolio composition and rebalancing materially change the interpretation of returns and risk; approval is required before implementation.
