# IT-03 - Methodology proposal and synthetic examples

- **Status:** Methodology and scope accepted in the owner's general review on December 28, 2026
- **Purpose:** Support [TICKET-IT03-001](../tickets/TICKET-IT03-001.md), not report actual portfolio metrics.
- **Input:** The observed IT-02 portfolio values and interval returns described in the [IT-02 validation report](IT-02_validation.md).

## Context and safeguards

The assessed IT-02 output has 1,741 observed valuation dates and 1,740 returns. The first date is a valuation, not a zero-return interval. There are 1,371 intervals of one calendar day, 6 of two days, 309 of three days, 49 of four days and 5 of five days. Equal asset dates do not prove that no market session is missing for both assets. Do not invent prices or returns on unobserved dates.

The examples below are synthetic and use simplified conditions. They do not measure actual IT-02 performance. Only the conventions explicitly identified as owner decisions are approved; other conventions remain candidates.

## 1. Total and annualized return

**Question:** How much did the simulated portfolio grow or fall across a stated period?

For positive starting value `V0` and ending value `V1`, the total return is `V1 / V0 - 1`. An annualized compounded rate, often called CAGR, is `(V1 / V0) ** (1 / years) - 1`. The implementation choices for short histories and invalid values are described below.

**Example:** CAD 100,000 becomes CAD 110,000 in exactly two years. Total return is `110000 / 100000 - 1 = 10%`. The annualized compounded equivalent is `sqrt(1.1) - 1 = 4.88088482%` per year. It does not imply the same gain occurred in each year.

**Owner decision (December 20, 2026):** Compare the first and last IT-02 portfolio values and annualize the compounded return using actual elapsed calendar days and 365.25 days per year: `(V1 / V0) ** (365.25 / elapsed_days) - 1`. This is an equivalent rate, not a constant realized annual return or a forecast. Annualizing short periods can be misleading.

**Implementation recommendation:** Require at least two strictly increasing, distinct UTC date labels and finite positive values. Missing or invalid input raises an explicit error. A history shorter than 365 calendar days still produces a result but is marked `short_history` because annualization can be misleading. The threshold is a disclosure rule, not a statistical guarantee. Reject calculations outside the supported numeric range rather than return infinity. These are implementation choices made at the owner's request, not additional owner-approved financial conventions.

## 2. Drawdown and maximum drawdown

**Question:** How far below a previous observed high did the simulated value fall?

For an observed value `Vt`, let `peak_t` be the largest observed value up to and including `t`. A signed drawdown is `Vt / peak_t - 1`; the maximum drawdown may be reported as its most negative value. Another valid presentation is its positive magnitude; the sign must be labeled.

| Observed value (CAD) | Peak so far (CAD) | Signed drawdown |
|---:|---:|---:|
| 100,000 | 100,000 | 0% |
| 110,000 | 110,000 | 0% |
| 99,000 | 110,000 | -10% |
| 108,900 | 110,000 | -1% |
| 121,000 | 121,000 | 0% |
| 108,900 | 121,000 | -10% |

The maximum drawdown is `-10%`, or a loss magnitude of `10%`. This example contains two equal worst drawdowns, so a date-reporting implementation would need a tie rule. The starting value participates in the running peak. Unobserved lows between valuations are not captured.

**Owner decision (December 20, 2026):** Express drawdowns as nonpositive percentages relative to the highest value observed so far, including the initial value; report maximum drawdown as the most negative observed drawdown.

**Implementation recommendation:** Use the same input validation and minimum two valuations as for return; reject a single starting observation rather than describe it as an observed decline. Return the complete signed drawdown series and its minimum, without choosing peak or trough dates. Equal minima are all preserved in the series; no date tie-break is needed.

## 3. Volatility: comparing candidate approaches

**Question:** How variable are the portfolio returns? Volatility is not the same thing as loss, and its interpretation depends on the return definition, observation period and method.

For a simple controlled example with two equal-length returns of `+2%` and `-2%`, the arithmetic mean is zero and their **sample** standard deviation (`n - 1` denominator) is approximately `2.828427%` per interval. Their compounded total return is `-0.04%`, not zero. Two observations are sufficient for this calculation but far too few to make a reliable inference about the portfolio.

| Candidate | How it could work | Advantages | Assumptions and limitations |
|---|---|---|---|
| Observed-interval standard deviation | Take sample standard deviation of IT-02 interval returns without annualizing. | Uses the existing returns without inventing observations. | Intervals have different lengths; the result describes the mixture of observed intervals and is not daily or annual volatility. It is not directly comparable to a fixed-frequency statistic. |
| Calendar-month endpoints | Construct consecutive monthly returns using a documented last-observed-valuation rule; compute their sample standard deviation and, under a stated time-scaling model, multiply by `sqrt(12)`. | More comparable fixed calendar periods; uses observed endpoints instead of fabricated daily values. | Endpoints may not be month-end or have equal elapsed durations; missing or stale endpoints and partial months need explicit rules. `sqrt(12)` is not universally valid, especially with serial dependence. Fewer returns reduce statistical precision. Month-end selection does not prove complete coverage. |
| Calendar-time model | Model log returns over each observed interval with variance proportional to elapsed calendar time and estimate annual volatility from the unequal-duration observations. | Uses actual interval durations without pretending each interval is one day. | Requires an explicit model, estimator and input constraints, including positive values. Constant variance per calendar day and assumptions about dependence may be poor around weekends and holidays; model uncertainty must be disclosed and tested. |
| Session-based scaling | Treat each interval as one market session and apply a `sqrt(252)` factor to session-return volatility. | Familiar convention if each interval truly represents one comparable trading session and assumptions hold. | IT-02 does not independently verify every market session. Intervals could span missing sessions; 252 and square-root scaling are assumptions, not facts established by the input. |

**Not recommended as a shortcut:** Divide each multi-day return by its elapsed days, take the standard deviation of those averages and call it daily volatility. Spreading a single realized return across unobserved days does not recover the fluctuations inside that interval.

**Owner decision (December 20, 2026):** Proceed with the monthly-endpoint direction described above, then agree on its detailed rules before coding.

**Owner decision (December 20, 2026):** Use only calendar months fully covered by the available analysis period, with the preceding observed month-endpoint needed to calculate the first return. A required month without an observed valuation must be reported explicitly, not silently skipped. For the IT-02 bounds, January 2020 and December 2026 are partial months; January can supply the preceding endpoint for February but is not itself a full return month. Data coverage and monthly endpoints still need validation; full calendar coverage does not prove complete market-session coverage.

**Owner decision (December 20, 2026):** Use the first and last observed valuation dates, inclusive, as the analysis bounds, interpreted as UTC calendar dates. A calendar month is eligible only when both its first and last calendar dates fall within those bounds. The endpoint for the preceding month is still required to calculate the first eligible month's return; a missing or stale required endpoint is an explicit error, not a reason to silently omit that return.

For the recorded IT-02 bounds of January 2, 2020 through December 7, 2026, the eligible return months are February 2020 through November 2026 inclusive. January's last observed valuation is the required starting endpoint, subject to the five-day check below. Eligibility from bounds does not establish that the actual endpoints exist or pass validation. This conservative rule may exclude a final month even if its final market session was observed but the series ends before the last calendar day; it does not establish exchange-session completeness.

**Owner decision (December 20, 2026):** Require at least 12 complete monthly returns; explicitly report insufficient history or a required month without a valuation. For monthly returns `r_1, ..., r_n`, compute their arithmetic mean `r_bar`, sample standard deviation `s = sqrt(sum((r_i - r_bar)^2) / (n - 1))`, and estimated annualized volatility `s * sqrt(12)`. Twelve is a project minimum, not a guarantee of statistical reliability. A zero volatility is valid when all retained returns are identical.

**Owner decision (December 20, 2026):** Every monthly endpoint used, including the preceding endpoint used to start the first return, must be the last observed valuation in its calendar month and no more than five calendar days before that month's last date. The difference is measured in calendar dates, with the month-end date itself at zero days: for a month ending on the 30th, the 25th is acceptable but the 24th is not. Fail explicitly if a required endpoint is older; do not fill or silently skip it. The five-day threshold is a project safeguard, not evidence that all market sessions are present or that a stale value has been detected in every case.

**Owner decision (December 20, 2026):** Reject missing, duplicate or non-increasing valuation dates and missing, non-finite or nonpositive portfolio values with an explicit error. Do not silently sort, fill or discard invalid observations. These checks complement, rather than replace, the upstream IT-02 validations.

**Synthetic check:** For 12 equal-length monthly returns alternating `+1%` and `-1%` six times each, the mean is `0%`, the sample monthly standard deviation is approximately `1.044466%`, and annualized volatility using `sqrt(12)` is approximately `3.618136%`. This is a calculation example, not a result for the actual portfolio.

**Interpretation:** Square-root scaling approximates the variability of an additive annual return when monthly variances are sufficiently comparable and serial covariances are negligible. Monthly returns here are simple returns: compounding and serial dependence can make the approximation differ from the volatility of realized annual compounded returns. The 12-return threshold does not test these assumptions or predict future volatility. The last observed dates in consecutive months are not necessarily separated by exactly one month.

**Limitations:** The monthly direction does not independently verify month-end market sessions or guarantee equal elapsed periods. A sensitivity comparison may be informative but does not prove an estimator correct. The implemented interface is documented in [TICKET-IT03-003](../tickets/TICKET-IT03-003.md).

## 4. Sharpe ratio

**Question:** How much average return above a specified benchmark or risk-free return was earned per unit of variation in the corresponding differential returns?

For aligned, equal-frequency returns, define each differential return as portfolio return minus benchmark return over the **same period**. A historical period Sharpe is their arithmetic mean divided by their sample standard deviation; zero standard deviation makes the ratio undefined.

**Example:** For three equal-length periods, differential returns are `+1%`, `-1%` and `+3%`. Their mean is `1%`, sample standard deviation is `2%`, and the period Sharpe is `0.5`. If those are monthly data, multiplying by `sqrt(12)` gives approximately `1.732` only under an appropriate time-scaling assumption; three observations are not a reliable basis for inference.

The benchmark must be economically and technically suitable. Assess a CAD source's instrument, tenor, observation period, publication and licensing, rate convention, conversion to the return interval, missing observations and use of information available at each period. A yield is not automatically an investable realized return. The US DGS10 yield is not automatically appropriate. The CORRA series identity, local snapshot and alignment to the IT-02 period have been checked; its use as a proxy for a CAD risk-free investment and point-in-time availability still require interpretation and review.

**Owner decision (December 21, 2026):** Use the Bank of Canada CORRA series `AVG.INTWO`, Canadian Overnight Repo Rate Average, as the Canadian risk-free benchmark. CORRA observations are daily annualized percentage values. Corrected to align with the Bank of Canada's official CORRA compounding method: for each eligible portfolio month, use the latest rate observation on or before the preceding valuation endpoint and subsequent rate observations before the target endpoint. Apply each rate only over its calendar-day interval until the next CORRA observation, clipped to the portfolio interval, using `1 + (corra / 100) * accrual_days / 365`; compound these ACT/365 factors and subtract the resulting monthly CORRA return from the portfolio monthly return. A Friday observation therefore accrues through the calendar days until the next published business-day observation, including weekends and holidays.

If no observation exists on or before a period start, fail explicitly. Do not interpolate or extend a rate beyond its next official observation. Duplicate or unordered CORRA dates and missing, non-finite or negative values are invalid; observed gaps longer than five calendar days fail explicitly. This gap control cannot distinguish a missing business-day record from a genuine multi-day bank holiday without an independent Canadian banking calendar. The excess-return sample standard deviation is used with `ddof=1`; if it is zero, Sharpe is undefined rather than replaced with zero or infinity. The period Sharpe is annualized by `sqrt(12)`.

The local source snapshot and its fingerprint are recorded in [TICKET-IT03-004](../tickets/TICKET-IT03-004.md). The calculation function accepts a provided data frame and does not download external data. Snapshot availability does not by itself establish point-in-time publication timing or make CORRA an investable realized return.

An annualized CAGR minus a rate divided by volatility is not automatically the historical Sharpe defined above. If a suitable benchmark cannot be justified, no ratio should be published and a scope change would require owner approval.

## 5. Rolling volatility

**Question:** How did variability change over time instead of being summarized by a single number?

For a purely illustrative window of three equal-length returns, `[-1%, 0%, +1%]` has a sample standard deviation of `1%`; the next window `[0%, +1%, +3%]` has approximately `1.527525%`. The comparison depends on consistent periods and the same window definition.

**Owner decision (December 25, 2026):** Include rolling volatility in IT-03. Use 12 consecutive monthly returns per window, advancing one month at a time. Apply the existing monthly-return and endpoint checks; missing required months or stale endpoints fail explicitly. Calculate the sample standard deviation and annualize it with `sqrt(12)`. Only full windows are reported, beginning with the twelfth return; each is labelled by the first day of its final calendar month, consistent with the monthly-return series. A window of a fixed number of irregular observations is not necessarily a fixed amount of time. Implementation evidence and limitations are recorded in [TICKET-IT03-006](../tickets/TICKET-IT03-006.md).

## Proposed validation and decision record

- Independently verify the examples above and encode approved cases as tests in subsequent tickets.
- Invalid, missing, non-finite, unordered, duplicate or insufficient inputs are handled explicitly rather than silently filled or discarded; the implemented behavior is documented in the individual tickets.
- Discuss the candidate methods and intended outputs with the owner, record approvals and update the ticket scope before implementation.
- Local results and implementation evidence are documented in their tickets; the owner reviewed the indicator results and accepted the methodology. Hosted CI evidence and the remaining IT-03 handoff are tracked in [TICKET-IT03-005](../tickets/TICKET-IT03-005.md).

## References for methodology review

- William F. Sharpe, [The Sharpe Ratio (1994)](https://web.stanford.edu/~wfsharpe/art/sr/sr.htm): differential returns and the dependence of time aggregation on assumptions.
- Andrew W. Lo, [The Statistics of Sharpe Ratios (2002)](https://doi.org/10.2469/faj.v58.n4.2453): limitations of simple time scaling, including serial correlation.
