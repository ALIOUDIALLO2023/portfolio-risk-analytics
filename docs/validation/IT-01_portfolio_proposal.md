# IT-01 - Reference portfolio proposal

- **Ticket:** [TICKET-IT01-002](../tickets/TICKET-IT01-002.md)
- **Prepared:** December 14, 2026
- **Decision status:** Approved by the project owner on December 14, 2026
- **Purpose:** Educational analysis and testing, not investment advice

The project owner explicitly approved the summarized portfolio and conventions in the project conversation on December 14, 2026. The approved portfolio is a research example, not an investment recommendation. Portfolio calculations remain dependent on the alignment and missing-data rules in IT01-003 and completion of IT-01.

## Approved universe and initial allocation

| Symbol | Asset | Trading currency | Illustrative role | Initial target weight |
|---|---|---|---|---:|
| XEQT.TO | iShares Core Equity ETF Portfolio | CAD | Diversified equity exposure | 60% |
| ZAG.TO | BMO Aggregate Bond Index ETF | CAD | Canadian bond exposure | 40% |
| **Total** | | | | **100%** |

The 60/40 split is an illustrative convention, not a result of optimization or a recommendation for any investor. The weights sum to 100%; for future numerical validation, accept an absolute difference from 100% of at most 0.000001 percentage points.

Two funds make the initial model easier to explain while allowing equity and bond behavior to be compared. They can still lose value, including at the same time. Diversification does not eliminate risk or guarantee performance. The source data does not establish exact underlying holdings or sector exposures; those require separate, dated sources.

## Approved conventions

| Decision | Approved convention | Reason and limitation |
|---|---|---|
| Base currency | CAD | Both selected instruments are quoted in CAD, so this example does not need a separate currency conversion of their quoted prices. Foreign holdings may still create currency exposure. |
| Observation period | January 2, 2020 through December 7, 2026, inclusive, in UTC | Both selected symbols have observations throughout this assessed range; the final usable return dates remain subject to the alignment rules in IT01-003. |
| Initial value | CAD 100,000, hypothetical | A round number that makes simulated gains and losses easier to interpret. |
| Initial allocation | 60% XEQT.TO and 40% ZAG.TO at the first included valuation date | The initial value is a starting valuation, not a return earned on that date. |
| Rebalancing | Daily to the target weights at the end of each included valuation date | This simplifies a constant-weight educational example; it can differ materially from a buy-and-hold or less frequently rebalanced portfolio. |
| Weight timing | After each day's return, rebalance to target at that day's closing valuation; those target weights apply to the following included return interval. | Initial target weights apply to the first included interval after the starting valuation; do not use same-day end weights to calculate the return just completed. |
| Costs and taxes | Exclude trading costs, spreads, slippage and investor taxes. | Results are idealized; frequent rebalancing could incur substantial real-world costs. Fund-level fees reflected in market prices are not added again. |
| Distributions | Use the provider-adjusted close series already in Project 1; do not add a separate cash distribution series. | Provider adjustments and revisions are not a guarantee of complete or accurate total returns. Distribution treatment needs verification before describing results as total returns. |
| Positions and leverage | Long-only; no short positions, borrowing, leverage or additional cash allocation. | Keeps the reference model simple; target weights sum to the full initial value. |

The initial observation for each selected asset has no prior observed close and therefore no source simple return. The starting valuation is not a return observation; the first usable portfolio return is for a subsequent aligned interval. IT01-003 must specify the calendar, missing-data and interval rules before calculations are implemented.

## Evidence and outstanding risks

The [source data assessment](IT-01_data_assessment.md) identifies the analyzed input by SHA-256 `418f0b61fd82967603d7158120dbdac6e8d416cc9e34f694e73c7c9796d906f1`. On December 14, 2026 the input hash was checked again and matched that assessed snapshot.

The assessment reports 1,741 observations for each selected asset from January 2, 2020 through December 7, 2026, zero missing close prices, and one missing simple return on the first observation. All eight CAD assets share the same observed dates. This does not independently establish a complete exchange-session calendar or guarantee data accuracy.

Prices are provider-adjusted and may be revised. The portfolio is exposed to equity, bond, interest-rate and potentially foreign-currency risks. CAD trading currency does not eliminate foreign-currency exposure within XEQT.TO. The Project 1 US ten-year yield is not automatically an appropriate CAD risk-free rate; selecting one for a future Sharpe ratio remains outside this proposal.

## Alternatives considered

- **Buy and hold:** start with the same weights but let them drift as prices change. It may be more intuitive for a long-term investor, but produces different results from daily rebalancing.
- **Monthly rebalancing:** reduces the assumed rebalancing frequency, but needs a precise rule for identifying the last eligible valuation date of each month and for handling unavailable observations.
- **Additional Canadian equity ETFs or individual stocks:** can illustrate concentration and asset selection, but may overlap with holdings already represented in XEQT.TO. Exact overlap requires holdings data not present in the assessed input.
- **SPY or TLT in USD:** adds direct USD instruments but requires explicit exchange-rate conversion and handling of differing market calendars and the documented missing-price issue.

## Decision record

| Item | Status |
|---|---|
| Universe and target weights | Approved: 60% XEQT.TO and 40% ZAG.TO |
| Base currency, dates and initial value | Approved: CAD; January 2, 2020 through December 7, 2026 UTC; hypothetical CAD 100,000 |
| Rebalancing, timing and other assumptions | Approved as summarized in the conventions above |
| Owner approval and date | Explicitly approved in the project conversation on December 14, 2026 |

Approval applies to the reference portfolio and its stated conventions, not to an investment decision. The [alignment and missing-data decision](IT-01_alignment_proposal.md) was separately approved under IT01-003.
