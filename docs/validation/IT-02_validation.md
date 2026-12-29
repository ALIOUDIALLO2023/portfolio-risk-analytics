# IT-02 - Reproducibility and validation report

- **Status:** Validated locally and in hosted CI
- **Purpose:** Validate the educational return/value pipeline, not provide investment advice

## Reproducibility

Use the project's supported Python 3.12 environment from the repository root:

```powershell
python --version
python -m pip install -e ".[test]"
python -m pytest -q
python scripts\build_portfolio_output.py
```

The generation command defaults to the sibling Project 1 file
`01_Pipeline_Donnees_Financieres/data/processed/market_indicators.parquet` and writes
`data/processed/it02_portfolio_returns.parquet`. Override either path with `--input` or `--output`.
The input is read only. The script refuses to overwrite the input and restricts output inside this
repository to the Git-ignored `data/processed/` directory. Generated market data remains local and
must not be committed.

The command prints a JSON validation summary to the terminal, including the source fingerprint,
exclusions, observation counts, output period, return count and initial/final simulated values.
The output Parquet is a local artifact; it is not part of this repository.

## Source snapshot and local integration

| Check | Result |
|---|---|
| Source | Project 1 `data/processed/market_indicators.parquet` |
| SHA-256 | `418f0b61fd82967603d7158120dbdac6e8d416cc9e34f694e73c7c9796d906f1` |
| Source rows | 17,410 |
| Rows excluded by symbol | 13,928 |
| Selected assets | XEQT.TO and ZAG.TO, CAD |
| Selected observations | 1,741 per asset; 3,482 total |
| Requested and observed bounds | 2020-01-02 through 2026-12-07 UTC, inclusive |
| Selected rows outside requested bounds | 0 |
| Matching dates and required boundaries | Passed for both assets |
| Selected close, currency, duplicate and date validations | Passed |
| Source simple-return diagnostics | One missing value per asset on 2020-01-02; no non-finite values |
| Portfolio output | 1,741 valuation rows, of which 1,740 have calculated interval returns |

The source hash printed by the generation run matched a second hash of the source after the run.
The integration was read-only with respect to the Project 1 input. No market data or generated
Parquet was staged or committed.

Observed portfolio interval lengths are measured in calendar days, not assumed daily sessions:

| Elapsed calendar days | Portfolio intervals |
|---:|---:|
| 1 | 1,371 |
| 2 | 6 |
| 3 | 309 |
| 4 | 49 |
| 5 | 5 |

The first valuation date is the hypothetical CAD 100,000 starting value and has no earned return.
The 60/40 target weights apply to each interval between consecutive observed valuations, with
rebalancing at an included valuation close for the following interval.

## Output schema

The generated Parquet has one row per included valuation date and these eight columns:

| Column | Parquet/Pandas type | Meaning |
|---|---|---|
| `date` | UTC timestamp, non-null | Valuation date |
| `interval_start_date` | Nullable UTC timestamp | Previous included valuation; null for initial valuation |
| `interval_end_date` | UTC timestamp, non-null | End of the return interval; equals `date` |
| `elapsed_calendar_days` | Nullable 64-bit integer | Calendar days from interval start; null for initial valuation |
| `xeqt_return` | Nullable 64-bit float | XEQT.TO return for the interval ending on this date |
| `zag_return` | Nullable 64-bit float | ZAG.TO return for the interval ending on this date |
| `portfolio_return` | Nullable 64-bit float | 60/40 weighted return for the interval ending on this date |
| `portfolio_value` | 64-bit float | Simulated CAD value at the valuation date |

The initial row contains the starting valuation, not a zero-return interval. Returns are calculated
from the aligned adjusted close prices. The source `simple_return` column is diagnostic only and is
not used to calculate asset or portfolio returns.

## Synthetic validation and CI

- `python -m pytest -q` passed **33 tests** under Python 3.12.5.
- The tests include the independent +2% / -1% asset example, which produces a +0.80% 60/40
  interval return and CAD 100,800 after the first interval, as well as multi-interval compounding,
  weight application, interval integrity and invalid inputs.
- Pylance reported no diagnostics in the output-generation script or portfolio calculation module.
- `.github/workflows/tests.yml` installs the project and test extra on Python 3.12 and runs only
  the synthetic test suite on pushes to `main` and `iteration/**`, and pull requests targeting
  `main`. It has read-only repository permissions and does not fetch, require, cache, print or
  upload the local dataset or generated market output.
- Hosted run [50516731477](https://github.com/ALIOUDIALLO2023/portfolio-risk-analytics/actions/runs/50516731477)
  succeeded on commit `48c6bba`. It installed the project dependencies and passed the synthetic
  suite using the updated Node.js 24-compatible GitHub Actions.
- After PR #11 was merged, the synthetic suite passed locally on merge commit `5f3cf73` (33 tests)
  and the [merge-commit CI run 50528638937](https://github.com/ALIOUDIALLO2023/portfolio-risk-analytics/actions/runs/50528638937)
  succeeded. These checks do not imply that hosted CI accessed the local market data.

## Limitations and IT-03 handoff

- Matching observed dates do not prove that a market session missing from both assets was detected.
  The local file was identified and validated against the implemented rules, not certified as a
  complete exchange calendar.
- Provider-adjusted closes may be revised and are not independently verified total returns.
- Rebalancing is idealized at every included valuation close and excludes transaction costs,
  spreads, slippage and investor taxes. Multi-day gaps remain multi-day return intervals.
- The simulated result is educational and is not an investor's realized return or investment
  advice.
- IT-02's calculations and output have been reviewed. Before Sharpe ratio
  calculations, select and justify a CAD risk-free rate; the Project 1 US DGS10 yield is not
  automatically appropriate. Define annualization and interpret multi-day intervals explicitly.
- No volatility, drawdown, Sharpe ratio, VaR or other risk metric was implemented in IT-02.
