# IT-01 - Alignment and missing-data decision

- **Ticket:** [TICKET-IT01-003](../tickets/TICKET-IT01-003.md)
- **Prepared:** December 14, 2026
- **Decision status:** Approved by the project owner on December 14, 2026
- **Scope:** The approved XEQT.TO / ZAG.TO reference portfolio and its assessed input snapshot

The project owner explicitly approved this proposal as written in the project conversation on December 14, 2026. This document records the approved data-handling rules for IT-02; it does not implement portfolio calculations or change the [portfolio conventions](IT-01_portfolio_proposal.md). IT-02 must still wait for IT-01 validation and handoff.

## Context and limitations

The [source assessment](IT-01_data_assessment.md) reports 1,741 observed dates for each selected asset, identical observed date sets, no missing close values, and one missing source simple return on each asset's first observation. These findings refer to the snapshot identified by SHA-256 `418f0b61fd82967603d7158120dbdac6e8d416cc9e34f694e73c7c9796d906f1`; they must be rechecked for a different input.

The 67 missing CAD weekdays in the assessed range were manually reconciled against published TMX holiday notices. This does not constitute a complete independently validated exchange-session calendar. A date missing from *both* assets cannot be detected by comparing their observed dates alone. Do not claim that common observations prove complete trading-session coverage.

## Approved rules

| Topic | Approved treatment |
|---|---|
| Selection and dates | Select exactly XEQT.TO and ZAG.TO for the approved inclusive range, January 2, 2020 through December 7, 2026. Convert timezone-aware timestamps to UTC before deriving dates; reject missing or timezone-naive timestamps. These are UTC valuation-date labels, not a claim that the source timestamp is the actual exchange closing time. |
| Valid observations | Require one row per selected symbol and UTC date, the expected CAD currency, and a finite, strictly positive `close`. Stop and report duplicates, invalid or missing values, unexpected currency, missing selected assets, or UTC date collisions rather than selecting a row arbitrarily. Ignore unrelated symbols and observations outside the range, but report the selection and their counts. |
| Observed calendar | Compare the selected assets' observed UTC date sets. Require them to match exactly and include both approved boundary dates; otherwise stop and report the symbol, dates and reason. Require at least two common valid observations. No forward fill, interpolation, implicit dropping or zero-price substitution. |
| Calendar assurance | Use the matched observed dates as the valuation sequence, not as proof of all exchange sessions. Report that shared missing sessions cannot be found without an independent session calendar. If such a calendar is later introduced, its source, version, exceptional closures and effect on this policy require separate review. |
| Initial date | The first valid common date is the starting valuation, with no preceding portfolio return. A missing source return there is expected; do not fill it with zero or treat it as earned performance. |
| Returns | For every later date, calculate each asset's simple return from its valid closes on the **same preceding and current dates**: `close_current / close_previous - 1`. The source `simple_return` is not used as the calculation input; missing source returns therefore do not require filling, and source-return discrepancies are not silently substituted. Report any missing or non-finite source returns by symbol and date as diagnostic information. |
| Interval and weights | Record both endpoint dates and elapsed calendar days for every interval. Apply the previously approved 60% / 40% target weights to the return from one included valuation date to the next; rebalance at that next valuation close for the following interval. Weekends and holidays can make intervals longer than one calendar day, so do not describe every interval as one calendar day. |
| Detected gaps and errors | If one selected asset lacks an observed date that the other has, stop the calculation and list all non-common dates and affected symbols. Do not bridge the gap, even if a common-date intersection would be possible; investigate and make a separately approved decision before changing the input or policy. Invalid selected prices or required boundary dates also stop execution. |
| Reporting | On success or failure, record input identity and hash, UTC convention, requested and observed bounds, selected symbols, row counts, source-return missing/non-finite counts and dates, exclusions outside scope, non-common dates, validation errors, interval endpoints, and the calendar-assurance limitation. A failed validation must produce a clear failure status and no successful portfolio result. No exception is silently repaired. |

This decision deliberately favors stopping over shortening the approved period or bridging a detected gap. It cannot detect all shared omissions without additional calendar evidence. A valid observed interval may span multiple calendar days, and absent independent session evidence it cannot be asserted that every such interval spans exactly one exchange session. This approach does not establish a general policy for mixed-market or mixed-currency portfolios.

## Worked synthetic examples

Prices below are illustrative and are not Project 1 observations. Returns are shown to two decimal places. They explain the approved rule, not an implemented result.

### A. Aligned observations and the first missing return

| UTC date | XEQT close | ZAG close | Source return |
|---|---:|---:|---|
| 2024-01-02 | 100 | 100 | Missing for both |
| 2024-01-03 | 102 | 99 | Not used |

January 2 is the initial valuation, not a zero-return day. For January 2 to January 3, the calculation gives XEQT `102 / 100 - 1 = +2.00%` and ZAG `99 / 100 - 1 = -1.00%`. Both cover the same endpoints; the illustrative 60/40 portfolio interval return is `0.6 x 2% + 0.4 x (-1%) = +0.80%`. The target weights are applied at the start of this interval and reset at the January 3 close for the next interval.

### B. One asset misses an observed trading date

| UTC date | XEQT close | ZAG close |
|---|---:|---:|
| 2024-01-02 | 100 | 100 |
| 2024-01-03 | 101 | Missing |
| 2024-01-04 | 102 | 102 |

January 3 is observed for XEQT but not ZAG. Stop and report the missing ZAG observation and date; do not fill, drop January 3, or produce a portfolio return across the gap. If precomputed January 4 returns were combined, XEQT's `102 / 101 - 1 = +0.99%` would cover January 3 to January 4, while ZAG's `102 / 100 - 1 = +2.00%` would cover January 2 to January 4. Their endpoints differ, so combining them would be invalid.

### C. Different observed market calendars

Suppose asset A is observed on Monday, Tuesday and Wednesday, while asset B is observed on Monday and Wednesday because its market is closed on Tuesday. Date-set comparison detects Tuesday as non-common, but it does not determine the cause. Under this decision execution stops and reports the mismatch; a verified closure is not automatically filled or dropped. A mixed-market portfolio needs a separately approved calendar and valuation policy.

### D. A date absent for both assets

Suppose both assets are observed on Monday and Wednesday but neither has a Tuesday row. Their observed date sets match. Without an independently verified session calendar, the comparison alone cannot establish whether Tuesday was a closure or a shared data omission. The approved sequence uses Monday and Wednesday as consecutive observed endpoints, discloses the limitation and records the two-calendar-day interval. This is not a certificate of complete coverage or of a single-session return.

## Alternatives and trade-offs

| Alternative | Decision | Consequence |
|---|---|---|
| Intersect dates, then calculate from common closes | Not selected for detected mismatches | Avoids mixing endpoints but bridges gaps and changes the valuation/rebalancing sequence; would need explicit approval. |
| Intersect dates after using source returns | Rejected | Source returns can have different starting dates and cannot safely be combined. |
| Forward fill or interpolate missing prices | Not selected | Introduces unobserved values and can conceal data-quality issues. |
| Drop affected dates or shorten the approved period | Not selected automatically | Changes the sample or approved bounds and may bias the analysis; requires an explicit decision. |
| Require an independent exchange calendar before any analysis | Not selected as a current prerequisite | Stronger gap detection, but requires a sourced, versioned and validated calendar; the observed-calendar limitation must remain visible. |

## Impact on the approved period

The requested bounds remain January 2, 2020 through December 7, 2026 inclusive. For the assessed snapshot, the assessment reports both endpoints and identical observed dates, so no change to the requested bounds is currently indicated. This is not a new execution of the rules or proof of session completeness. On a refreshed or changed input, revalidate the hash, bounds and selected date sets; stop rather than silently alter the period when a required bound or selected observation is absent.

## IT-02 handoff: required implementation and tests

Only implement after these rules are approved and IT-01 exit criteria are met.

1. Normalize aware timestamps to UTC before extracting dates; test offset-crossing midnight, naive/missing timestamps and two timestamps colliding on one symbol/date.
2. Select the two approved symbols and bounds; test exact inclusive endpoints, missing assets or bounds, fewer than two observations, unrelated records and explicit counts.
3. Validate one CAD row per symbol/date and finite positive prices; test duplicates, null, zero, negative, infinity, NaN and wrong currency. Fail without producing a portfolio result.
4. Compare date sets before calculating; test the internal missing-date and different-calendar examples, report exact dates and symbols, and ensure no fill, silent exclusion or bridging.
5. Test the first valuation and missing source returns, including an internal missing or non-finite source return: report it while recalculating from valid aligned closes. Do not convert a missing first return to zero.
6. Calculate aligned asset returns using the same endpoints and test the +2%, -1%, +0.80% example, target-weight timing and an interval crossing a weekend. Preserve endpoint dates and elapsed days.
7. Test a shared omitted date with no independent calendar: disclose that it cannot be detected, retain the observed endpoints and never claim complete session coverage. Check success and error reports contain the required evidence.
8. Reassess these tests and the policy if the asset universe, input snapshot, calendar evidence or approved rebalancing convention changes.

## Decision record

| Item | Status |
|---|---|
| Date, selection and observed-calendar policy | Approved as written |
| Missing data, invalid observations and interval handling | Approved as written |
| Alternatives, examples and IT-02 handoff | Approved as part of the written proposal |
| Approval | Explicitly approved by the project owner in the project conversation on December 14, 2026 |

The shared-omission limitation remains accepted for this scoped decision; approval is not proof of complete session coverage. Ticket validation documents the decision and examples, not an implemented or tested portfolio calculation.
