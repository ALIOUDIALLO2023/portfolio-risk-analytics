# TICKET-IT03-004 - CORRA excess returns and Sharpe ratio

- **Iteration:** IT-03
- **Priority:** High
- **Status:** Validated - implementation and owner review complete
- **Dependencies:** IT03-001 method decisions, approved CORRA source and IT-02 portfolio values

## Objective

Calculate a historical monthly Sharpe ratio only with an explicit CAD risk-free benchmark. Use the Bank of Canada CORRA series `AVG.INTWO`, align it to fully covered portfolio months and report missing or undefined observations rather than infer them.

## Approved convention

- Portfolio source: validated IT-02 observed portfolio values.
- Risk-free source: Bank of Canada CORRA (`AVG.INTWO`), expressed as an annualized percentage in the CORRA column.
- Monthly portfolio return: last observed endpoint divided by preceding observed endpoint minus one.
- Monthly CORRA return: use the latest rate observation on or before the preceding portfolio endpoint and subsequent observations before the target endpoint. Apply each annualized percentage only over its official calendar-day span until the next CORRA observation, clipped to the portfolio interval: `1 + (corra / 100) * accrual_days / 365`. Compound these ACT/365 interval factors. A Friday rate therefore accrues over the calendar days through Monday when Monday is the next observation; a prior rate can cover a bank holiday only until the next official observation.
- Excess return: portfolio monthly return minus monthly CORRA return.
- Historical period Sharpe: arithmetic mean of monthly excess returns divided by their sample standard deviation (`ddof=1`).
- Annualized Sharpe: period Sharpe multiplied by `sqrt(12)`.
- Undefined case: zero excess-return standard deviation returns `None`; it is not changed into zero or infinity.

## Scope

- Accept portfolio DataFrames with `date` and `portfolio_value`.
- Accept CORRA DataFrames with `date` and `corra`.
- Require UTC calendar-date timestamps at midnight, unique and increasing dates, finite positive portfolio values and finite non-negative CORRA values. Require a CORRA observation on or before each monthly accrual start and reject observed gaps longer than five calendar days.
- Use fully covered calendar months and reject required portfolio or CORRA observations that are missing or too old.
- Do not download external data in the calculation function; use the identified local snapshot for the documented integration.
- Do not interpolate rates or extend any observation beyond the next published observation; a preceding observation may cover the start only up to that next publication.
- Return dated portfolio, CORRA and excess monthly series and the annualized Sharpe ratio.

## Acceptance criteria

- [x] Synthetic tests verify monthly excess returns and `sqrt(12)` annualization.
- [x] Missing or invalid CORRA observations fail visibly.
- [x] Zero excess-return standard deviation returns an undefined Sharpe result.
- [x] A real local CORRA snapshot is identified, hashed, aligned and recorded.
- [x] Results are reviewed before this ticket is marked validated.

## Implementation and validation

- Added `calculate_sharpe_ratio` and `SharpeResult` to [performance.py](../../src/portfolio_risk/performance.py).
- Synthetic coverage was added to [test_performance.py](../../tests/test_performance.py).
- Corrected the CORRA accrual to apply each observation over actual calendar days until the next observation on an ACT/365 basis, following the [Bank of Canada CORRA methodology](https://www.bankofcanada.ca/rates/interest-rates/corra/methodology-calculating-corra/).
- Added synthetic long-weekend and bank-holiday cases, including explicit failures when a rate history is unavailable at the period start or observed rates have a gap longer than five days.
- Downloaded the official [Bank of Canada Valet observation series](https://www.bankofcanada.ca/valet/observations/AVG.INTWO/json?start_date=2020-01-01&end_date=2026-12-07) to the Git-ignored local path `data/processed/corra_avg_intwo_2020-2026.json`. It contains 1,728 business-daily observations from January 2, 2020 through December 7, 2026, with no duplicate or missing values in the downloaded observations. Maximum gap between published observations is five calendar days.
- Local snapshot SHA-256: `ce0ae5203b9aa70633a1b2fa5617720ad7ed0a46ceb8fedb0640251144909ef8`.
- Read-only alignment to the IT-02 local output produced 82 monthly observations, mean monthly excess return `0.49789039%`, sample standard deviation `2.70765145%`, and annualized Sharpe approximately `0.63698852`. The CORRA and IT-02 input file fingerprints were unchanged by the calculation.
- These findings identify the downloaded snapshot and describe its observations; they do not independently certify an exchange/holiday calendar, point-in-time publication timing, or an investment-ready benchmark.
- External download and publication remain outside the calculation function. The local snapshot remains Git-ignored and is not committed.
- On December 28, 2026, the owner explicitly validated the reported results and accepted the stated limitations.

## Limitations

CORRA is an overnight Canadian repo rate identified by the Bank of Canada as Canada's risk-free rate. The official accrual convention uses calendar-day spans on ACT/365; observations are published on business days, and one rate accrues only until the next published observation, including across weekends and holidays. The implementation allows the latest preceding observation to cover a portfolio period start on a non-publication day, checks that no observed gap exceeds five days, and does not independently verify a Canadian bank-holiday calendar. Monthly alignment uses observed portfolio valuation endpoints and can conceal intramonth movement. Sharpe remains sensitive to serial correlation and sample length. Historical Sharpe is not a forecast or investment recommendation.
