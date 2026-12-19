# TICKET-IT02-002 - Build and test rebalanced portfolio returns and values

- **Iteration:** IT-02
- **Priority:** High
- **Status:** Planned
- **Dependencies:** TICKET-IT02-001

## Objective

Calculate the approved hypothetical portfolio's interval returns and simulated value series from validated, aligned asset returns.

## Scope

- Apply the approved 60% XEQT.TO / 40% ZAG.TO target weights to each interval from the preceding included valuation to the current one.
- Calculate portfolio interval return from aligned asset returns and compound the value from the approved hypothetical CAD 100,000 starting valuation.
- Model rebalancing at each included valuation close so target weights apply to the following interval, not retrospectively to the interval just completed.
- Validate weights, required return values, interval alignment, ordering and the initial valuation.
- Add synthetic unit tests for known portfolio returns, compounded values, rebalancing timing and invalid inputs.

## Acceptance criteria

- [ ] Portfolio interval returns use the approved weights and aligned return intervals.
- [ ] The first included date is the CAD 100,000 starting valuation, not an earned zero-return interval.
- [ ] Each subsequent value equals the previous value multiplied by one plus the corresponding portfolio interval return.
- [ ] Target weights apply to the next interval following each closing valuation; tests detect retrospective weight application.
- [ ] Invalid weights, missing or non-finite returns, incompatible intervals and invalid initial values fail visibly.
- [ ] Synthetic expected returns and values are verified independently and by automated tests.

## Planned validation

- Use the approved +2% / -1% aligned example to verify a +0.80% interval return.
- Verify value compounding and a multi-interval example with manually calculated expected results.
- Test boundary, invalid-input and rebalancing-timing cases.

## Expected deliverables

- Portfolio return and simulated value functions using the validated output of TICKET-IT02-001.
- Synthetic tests and ticket validation evidence.

## Validation result

Not started; implementation depends on TICKET-IT02-001.

## Risks

Daily target-weight rebalancing is an idealized convention without trading costs or taxes; document it and do not describe the output as an investor's realized return.
