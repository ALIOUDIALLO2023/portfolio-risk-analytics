# Pillar 2 - BI and Risk Analytics

## Objective
Transform financial data into actionable risk indicators and dashboards.

## Deliverables
- `data/`: prepared datasets.
- `powerbi/`: semantic model and reports.
- `src/`: VaR, return, volatility, and stress-test calculations.
- `reports/`: summaries, limitations, and recommendations.

## Expected results
- Portfolio dashboard.
- Historical and simulation-based VaR.
- Drawdown, Sharpe ratio, and sector exposure.
- Stress scenarios with explicit assumptions.

## Project tracking

Work is organized into iterations, with tickets and validation evidence, building on Project 1.

- [Iteration plan](docs/iterations/ITERATION_PLAN.md)
- [IT-01: portfolio definition and data assessment](docs/iterations/IT-01_portfolio_and_data_assessment.md)
- [IT-02: portfolio returns and simulated value](docs/iterations/IT-02_portfolio_returns_and_value.md)

## IT-02 local output

Install the declared project and test dependencies, then run the generation command from the
project root using the project's Python 3.12 environment:

```powershell
python -m pip install -e ".[test]"
python scripts\build_portfolio_output.py
python -m pytest -q
```

The command reads the assessed Project 1 Parquet file by default and writes
`data/processed/it02_portfolio_returns.parquet`. Both paths can be overridden with `--input` and
`--output`. Outputs within this repository are restricted to the Git-ignored `data/processed/`
directory; outputs outside the repository may also be selected. The source is read-only, and
generated market-derived output must not be committed. See the
[IT-02 reproducibility and validation report](docs/validation/IT-02_validation.md) for the schema,
source snapshot, results, and limitations. Hosted CI runs only the synthetic tests and does not
access this local data.
