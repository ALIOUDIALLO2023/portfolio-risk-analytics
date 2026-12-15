# IT-01 - Iteration validation and IT-02 handoff

- **Ticket:** [TICKET-IT01-004](../tickets/TICKET-IT01-004.md)
- **Review prepared:** December 14, 2026
- **Decision:** Validated and closed by the project owner on December 14, 2026
- **Purpose:** Assess the educational reference portfolio and data-handling foundation, not provide investment advice

The project owner explicitly approved closing IT-01 and accepted the summarized residual limitations for the educational example in the project conversation on December 14, 2026. This records that decision; it does not claim that every line of this report was individually reviewed. IT-02 is eligible for separate planning and implementation under the handoff conditions, but has not been started.

## Evidence and timeline

| Item | Evidence and result |
|---|---|
| Assessed input | Project 1 `data/processed/market_indicators.parquet`; SHA-256 `418f0b61fd82967603d7158120dbdac6e8d416cc9e34f694e73c7c9796d906f1`. The [data assessment](IT-01_data_assessment.md) identifies the snapshot, schema, limitations and reproduction procedure. |
| Diagnostic | Read-only diagnostic recorded as validated December 11, 2026: 17,410 rows, 10 assets, no missing close values and no duplicate date-symbol groups. Each asset has one missing source simple return on its first observation. |
| Selected assets | XEQT.TO and ZAG.TO each have 1,741 observed UTC dates, the same observed date set, no missing close and one missing first source return. Bounds are January 2, 2020 through December 7, 2026. These findings do not establish complete exchange-session coverage. |
| Portfolio | [Portfolio decision](IT-01_portfolio_proposal.md) approved by the owner on December 14, 2026: 60% XEQT.TO / 40% ZAG.TO, CAD 100,000 initial value, CAD base and daily target-weight rebalancing at included valuation closes for the next interval. |
| Alignment | [Alignment decision](IT-01_alignment_proposal.md) approved by the owner on December 14, 2026, including stop-on-detected-date-mismatch and disclosure of the shared-omission limitation. |
| Current snapshot identity | On December 14, 2026 at 18:31:05 UTC-08:00, `Get-FileHash -LiteralPath 'C:\Sauvegarde_D\Data + IA + Finance\01_Pipeline_Donnees_Financieres\data\processed\market_indicators.parquet' -Algorithm SHA256` returned the matching SHA-256 above. This hash check did not rerun the diagnostic or prove that prices are correct. |

The assessment contains the repeatable diagnostic commands and dated TMX references. The 67 missing CAD weekdays across the observed range were manually reconciled to published TMX notices, with zero unmatched dates; this is not an independently validated session calendar. Project 1's code was reviewed at a pinned commit, but the run that produced the assessed data is not proven.

## Iteration acceptance review

| Iteration criterion | Current review outcome | Evidence |
|---|---|---|
| Portfolio, weights and their sum documented and approved | Supported: 60% + 40% = 100%; owner approval recorded. | [Ticket 2](../tickets/TICKET-IT01-002.md), [portfolio decision](IT-01_portfolio_proposal.md) |
| Coverage and anomalies measured for chosen assets | Supported for the identified snapshot and the scope of the assessment; calendar completeness is not proven. | [Ticket 1](../tickets/TICKET-IT01-001.md), [coverage and calendar assessment](IT-01_data_assessment.md) |
| Explicit selection and alignment rules, no implicit filling | Supported as an approved specification; implementation has not been tested or performed. | [Ticket 3](../tickets/TICKET-IT01-003.md), [alignment decision](IT-01_alignment_proposal.md) |
| Price and return conventions, limitations and residual risks documented | Supported: the owner accepted the summarized residual limitations for the educational scope. | [Data assessment](IT-01_data_assessment.md), [portfolio decision](IT-01_portfolio_proposal.md), [alignment decision](IT-01_alignment_proposal.md), residual risks below |
| Tickets completed and validation report links each criterion to evidence | Supported: tickets 1–3 are validated; ticket 4 records the owner's closure decision and this evidence review. | [Iteration tracking](../iterations/IT-01_portfolio_and_data_assessment.md), [ticket 4](../tickets/TICKET-IT01-004.md), this report |

## Checks and boundaries of evidence

| Check | Recorded result | What it does not establish |
|---|---|---|
| Source assessment, December 11, 2026 | Read-only diagnostic and manual holiday reconciliation recorded in the assessment. | Full calendar coverage, source correctness or exact producer run provenance. |
| Portfolio weights | 60% + 40% = 100%; documented acceptance tolerance is at most 0.000001 percentage points from 100%. | An optimized or recommended allocation. |
| Synthetic alignment arithmetic, December 14, 2026 | For prices 100 to 102 and 100 to 99, returns are +2%, -1%, and the 60/40 weighted example is +0.80%. For the different-endpoint example, 102/101 - 1 is approximately +0.99% versus 102/100 - 1 = +2%. | An executed portfolio pipeline or automated tests. The different-calendar and shared-omission examples are conceptual walkthroughs, not executed calendar tests. |
| File hash, December 14, 2026 | Current local input matches the assessed snapshot. | A new run of the diagnostic or any future input's identity. |
| IT-02 implementation tests | Specified in the [alignment handoff](IT-01_alignment_proposal.md); not yet implemented or executed. | Working return calculations, portfolio values or production readiness. |

## Residual risks and disposition

The owner accepted the summarized limitations presented at closure for this educational scope. The following actions and boundaries remain in force; acceptance does not resolve the underlying anomalies or establish data completeness.

| Risk or unresolved item | Impact | Action and responsible party | Handoff disposition |
|---|---|---|---|
| A trading session absent from both assets is not detectable from matching observed dates. | A multi-session or incomplete interval could be treated as consecutive observations. | IT-02 implementer: retain interval endpoints and elapsed days, disclose the limitation and test the shared-omission case. A separately reviewed, sourced calendar is needed for stronger assurance. | Accepted non-blocker for the specifically approved observed-calendar scope; not evidence of complete sessions. |
| Provider-adjusted prices may be revised and do not guarantee complete total returns. | Returns and comparisons may change or be mislabeled. | IT-02 implementer: preserve source identity and describe adjusted-price limitations; do not claim verified total returns. | Accepted non-blocker if disclosed; investigate further before any stronger total-return claim. |
| Quarantined SPY and TLT rows have missing OHLC values, with unknown cause and unproven run provenance. | Relevant to extending the universe to USD assets; not rows of the two-asset CAD example. | Project owner / future data investigator: investigate provenance and cause before relying on those rows or extending the portfolio; do not fill silently. | Accepted non-blocker for the current two-asset scope; blocks treating those rows as validated inputs. |
| Dataset or source/provider adjustments can change. | Earlier diagnostics may no longer apply to a new snapshot. | IT-02 implementer: identify and hash the actual input, rerun relevant validations on a changed file and preserve results. | A changed snapshot requires revalidation before relying on prior findings. |
| Rebalancing excludes costs and taxes, and both funds may lose value together. | Simulated results are idealized and may not resemble an investor's actual experience. | IT-02 implementer: document conventions and limitations with results. | Accepted non-blocker for the approved educational example. |
| FRED DGS10 is a US yield, not automatically a CAD risk-free rate. | Using it without justification could distort future Sharpe results. | Future performance/risk work and project owner: choose and justify an appropriate rate before calculating Sharpe. | Outside IT-02 return/value scope; blocks an unjustified Sharpe calculation. |

## IT-02 handoff

**Scope:** prepare the return and simulated value series from the two selected assets under the approved portfolio and alignment decisions; no IT-02 work has been performed here.

**Prerequisites:** IT-01 closure was explicitly approved; before implementation, re-identify the input used. If the file changes, rerun relevant checks rather than relying on the historical hash.

**Implementation requirements:** select the approved dates and assets; validate timezone-aware dates, CAD currency, positive finite prices, uniqueness and matched date sets; fail visibly on detected mismatches. Recalculate asset returns from aligned close endpoints, record interval dates and elapsed days, treat the first date as the initial valuation, apply 60/40 weights to the following interval and rebalance at included valuation closes. Disclose source and calendar limitations.

**Minimum verification:** execute the concrete cases in the [approved IT-02 test handoff](IT-01_alignment_proposal.md), including midnight conversion, invalid and duplicate data, missing dates, first missing return, aligned +0.80% example, weekend intervals, shared omissions, error reporting and rebalancing timing. Also verify the simulated value series from the approved CAD 100,000 initial valuation against known cases. Tests are requirements, not completed results.

## Final review decision

| Decision item | Current status |
|---|---|
| Evidence and residual risks | Summarized limitations accepted for the educational scope; earlier ticket decisions remain documented |
| IT-01 validated and closed | Yes, subject to the documented limitations and handoff conditions |
| IT01-004 validated and closed | Yes |
| IT-02 | Prerequisite IT-01 satisfied; implementation not started and will be planned separately |
| Decision date and reviewer | December 14, 2026; explicit approval by the project owner in the project conversation |
