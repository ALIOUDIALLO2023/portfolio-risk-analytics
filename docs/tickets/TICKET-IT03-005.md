# TICKET-IT03-005 - IT-03 validation and handoff

- **Iteration:** IT-03
- **Priority:** High
- **Status:** Validated - handoff documented
- **Dependencies:** Applicable IT03-001, IT03-002, IT03-003, IT03-004 and IT03-006 reviews

## Objective

Bring the IT-03 results, evidence and limitations together for owner review before closing
the iteration and preparing a handoff. This ticket does not by itself validate the other
tickets or authorize an IT-03 merge.

## Local results for review

The portfolio is simulated using the IT-02 series for 60% XEQT.TO and 40% ZAG.TO. The
identified portfolio file contains 1,741 observed valuations from January 2, 2020 through
December 7, 2026. Returns and drawdown use the full observed period; volatility and Sharpe
use 82 fully covered monthly returns.

| Indicator | Result | Meaning |
|---|---:|---|
| Total return | 73.74% | Change from the first to the last observed portfolio value |
| Annualized compounded return | 8.30% | Constant equivalent compounded annual rate over the observed period |
| Maximum observed drawdown | -21.99% | Largest observed fall relative to a previous observed peak |
| Annualized monthly volatility | 9.4051% | Sample standard deviation of monthly returns, scaled by `sqrt(12)` |
| Annualized Sharpe | 0.6370 | Mean monthly return above CORRA divided by its sample standard deviation, scaled by `sqrt(12)` |
| Rolling annualized volatility | 71 windows | 12-month windows: 14.7974% for the first, labelled January 2021; 7.2424% for the last, labelled November 2026 |

Rolling labels denote the final month in each window, not the underlying valuation date.
The Sharpe is a ratio, not a percentage return. Historical results are neither forecasts
nor investment advice.

## Evidence and current status

- [IT03-002](TICKET-IT03-002.md): return and drawdown implemented and locally reconciled;
  results and limitations validated by the owner on December 28, 2026.
- [IT03-003](TICKET-IT03-003.md): monthly volatility implemented, locally checked and
  reviewed by the owner; ticket marked validated.
- [IT03-004](TICKET-IT03-004.md): CORRA Sharpe implemented and locally checked;
  results and limitations validated by the owner on December 28, 2026.
- [IT03-006](TICKET-IT03-006.md): rolling volatility implemented and locally checked;
  results and limitations validated by the owner on December 28, 2026.
- [IT03-001](TICKET-IT03-001.md): methodology and scope accepted in the owner's general
  IT-03 review on December 28, 2026.
- On December 25, 2026, the full local test suite was rerun with the project Python
  3.12 environment: `python -m pytest -q`, **77 passed in 10.04s**.
- On December 28, 2026, the full local suite was rerun with
  `python -m pytest -q -p no:cacheprovider`: **77 passed in 16.70s**. Both identified
  input fingerprints again matched the values below.
- On December 28, 2026, the owner requested a general review and validation of IT-03.
  The indicator results and methodology are accepted.
- Hosted [CI run 52442890704](https://github.com/ALIOUDIALLO2023/portfolio-risk-analytics/actions/runs/52442890704)
  succeeded on IT-03 commit `bef7f507f66de4dc29b8bef17eb232f5c805e4a3`:
  **77 synthetic tests passed**. It did not use the local market data.
- [PR #12](https://github.com/ALIOUDIALLO2023/portfolio-risk-analytics/pull/12) merged
  into `main` as `78871f0dd8e8c00dab108e78147c2032606a37e9`. The
  [merge-commit CI run 52446218112](https://github.com/ALIOUDIALLO2023/portfolio-risk-analytics/actions/runs/52446218112)
  succeeded with **77 synthetic tests**. No Copilot code review was completed because
  the review quota was insufficient; successful tests are not a substitute for review.

## Identified inputs

- IT-02 local portfolio output SHA-256:
  `d25542f7c369e39f60285fdf423309597d9396cb99adab947f13431984981591`.
- Bank of Canada CORRA `AVG.INTWO` local snapshot SHA-256:
  `ce0ae5203b9aa70633a1b2fa5617720ad7ed0a46ceb8fedb0640251144909ef8`.
- The input files are Git-ignored local data. On December 25, 2026, both local SHA-256
  fingerprints were checked and matched the values above. Earlier local checks recorded
  unchanged fingerprints after the calculations; see the individual tickets for details.
  Repeat the checks at final handoff if the inputs or implementation change.

## Limitations

Observed dates do not establish complete exchange-session coverage, and month-end endpoints
can conceal intramonth movements. The CORRA gap check does not independently verify a
Canadian bank-holiday calendar or publication timing. Annualizing volatility and Sharpe
with `sqrt(12)` depends on scaling assumptions. Rolling windows overlap. The simulated
portfolio excludes transaction costs, spreads, slippage and taxes; the source can be revised.
CORRA is used as an approved risk-free proxy, not a demonstrated investable realized return.

## Handoff to IT-04

IT-04 can reuse the IT-02 portfolio series while explicitly accounting for unequal observed
intervals and the lack of independent exchange-calendar verification. Historical and
simulation-based VaR methods, horizon, lookback, confidence levels, sign convention and
simulation seed remain to be selected and tested. VaR is a model-dependent threshold,
not a maximum possible loss, and does not describe the magnitude of losses beyond it.
Keep local market data out of Git and use synthetic cases for automated tests.

## Acceptance criteria

- [x] Owner reviews and resolves the remaining methodology and indicator ticket statuses.
- [x] Re-run the local tests and verify the identified input fingerprints for final handoff.
- [x] Check current local results and interpretation against the individual tickets.
- [x] Verify hosted CI on the actual IT-03 changes when they are submitted; do not require
      or upload local market data.
- [x] Record residual limitations and prepare the handoff before requesting iteration closure.
