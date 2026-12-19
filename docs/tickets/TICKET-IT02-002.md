# TICKET-IT02-002 - Build and test rebalanced portfolio returns and values

- **Iteration:** IT-02
- **Priority:** High
- **Status:** Implemented; Ask review pending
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

- [x] Portfolio interval returns use the approved weights and aligned return intervals.
- [x] The first included date is the CAD 100,000 starting valuation, not an earned zero-return interval.
- [x] Each subsequent value equals the previous value multiplied by one plus the corresponding portfolio interval return.
- [x] Target weights apply to the next interval following each closing valuation; tests detect retrospective weight application.
- [x] Invalid weights, missing or non-finite returns, incompatible intervals and invalid initial values fail visibly.
- [x] Synthetic expected returns and values are verified independently and by automated tests.

## Planned validation

- Use the approved +2% / -1% aligned example to verify a +0.80% interval return.
- Verify value compounding and a multi-interval example with manually calculated expected results.
- Test boundary, invalid-input and rebalancing-timing cases.

## Expected deliverables

- Portfolio return and simulated value functions using the validated output of TICKET-IT02-001.
- Synthetic tests and ticket validation evidence.

## Implementation and validation result

Implemented after TICKET-IT02-001.

- Added `src/portfolio_risk/portfolio_returns.py` to validate target weights, initial value, UTC valuation dates, asset coverage, return values and consecutive aligned intervals.
- The default target weights are 60% XEQT.TO and 40% ZAG.TO, with a hypothetical CAD 100,000 initial valuation. The first date is a valuation only; its return is absent. Each later portfolio return applies the target weights to the asset returns for the interval ending on that date, and the portfolio value compounds from the preceding valuation.
- Added `tests/test_portfolio_returns.py` with synthetic tests for the approved +2% / -1% example, multi-interval compounding, custom target-weight rebalancing, interval dates and invalid inputs.
- Validation: `python -m pytest -q` passed all 33 tests in the project suite. Pylance reported no diagnostics in either new Python file, and `git diff --check` passed.
- The local Project 1 input was not used for this ticket; the full read-only integration validation remains part of IT02-003.
- The implementation is awaiting its pedagogical Ask review before the next ticket begins.

## Risks

Daily target-weight rebalancing is an idealized convention without trading costs or taxes; document it and do not describe the output as an investor's realized return.
