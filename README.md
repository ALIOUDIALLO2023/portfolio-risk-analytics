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
- [IT-03: performance and risk indicators](docs/iterations/IT-03_performance_and_risk.md)
- [IT-04: Value at Risk](docs/iterations/IT-04_value_at_risk.md)
- [IT-05: exposures and stress tests](docs/iterations/IT-05_exposures_and_stress.md)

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

## IT-03 return and drawdown calculations

The initial Python interface accepts the IT-02 output without modifying it:

```python
import pandas as pd

from portfolio_risk.performance import calculate_performance

portfolio = pd.read_parquet("data/processed/it02_portfolio_returns.parquet")
result = calculate_performance(portfolio)
print(result.total_return, result.annualized_return, result.maximum_drawdown)
print(result.start_date, result.end_date, result.observation_count, result.short_history)
print(result.drawdowns)
```

The approved monthly volatility direction can be calculated separately:

```python
from portfolio_risk.performance import calculate_monthly_volatility

monthly = calculate_monthly_volatility(portfolio)
print(monthly.monthly_return_count)
print(monthly.monthly_volatility)
print(monthly.annualized_volatility)
print(monthly.monthly_returns)
```

The monthly implementation uses only fully covered months within the first and last observed
UTC valuation dates, requires at least 12 monthly returns, rejects stale endpoints older than
five calendar days and uses sample standard deviation times `sqrt(12)`. It does not infer missing
prices or verify an independent exchange calendar.

Rolling annualized volatility uses the same monthly returns in consecutive 12-month windows:

```python
from portfolio_risk.performance import calculate_rolling_volatility

rolling = calculate_rolling_volatility(portfolio)
print(rolling.monthly_return_count, rolling.window_months)
print(rolling.annualized_rolling_volatility)
```

Only complete windows are returned. Each label is the first UTC day of the last month in that
window, not the valuation date. Required missing months, stale endpoints and insufficient history
raise an error. Overlapping windows are dependent, and `sqrt(12)` annualization is an
approximation; see [TICKET-IT03-006](docs/tickets/TICKET-IT03-006.md) for limitations.

CORRA-backed Sharpe results can be calculated separately when a daily CORRA data frame is
available:

```python
import json
from pathlib import Path

import pandas as pd

from portfolio_risk.performance import calculate_sharpe_ratio

snapshot = json.loads(
    Path("data/processed/corra_avg_intwo_2020-2026.json").read_text(encoding="utf-8")
)
corra = pd.DataFrame(
    {
        "date": pd.to_datetime([row["d"] for row in snapshot["observations"]], utc=True),
        "corra": [float(row["AVG.INTWO"]["v"]) for row in snapshot["observations"]],
    }
)
sharpe = calculate_sharpe_ratio(portfolio, corra)
print(sharpe.monthly_return_count)
print(sharpe.excess_monthly_returns)
print(sharpe.sharpe_ratio)
```

The implementation requires the CORRA columns `date` and `corra`, where `corra` is expressed as
a percentage, and compounds each observation over the corresponding monthly interval using
ACT/365 calendar days. The example reads the local Bank of Canada Valet JSON snapshot documented
in [TICKET-IT03-004](docs/tickets/TICKET-IT03-004.md); the calculation does not download or publish
external data. It rejects observed CORRA gaps longer than five calendar days. A missing
publication date at the start of an interval may use the latest preceding rate through its next
published observation; the code does not independently verify a Canadian bank-holiday calendar.
A zero excess-return standard deviation produces `None` rather than a numeric Sharpe ratio.

Returns and drawdowns are fractions: `-0.1` means a 10% loss. The annualized return is a
compounded equivalent based on 365.25 calendar days per year; `short_history` flags periods
shorter than 365 days. The function requires at least two strictly increasing UTC date labels
at midnight and finite positive portfolio values; invalid input raises `ValueError`. It does not
fill or sort observations. Drawdowns use observed peaks and do not capture unobserved lows.
For financial interpretation and remaining IT-03 decisions, see the
[methodology proposal](docs/validation/IT-03_methodology_proposal.md).

## IT-04 historical and simulation-based VaR

Both Value at Risk methods use the fully covered monthly returns accepted by
`calculate_monthly_volatility` (at least 12 returns; endpoints at most five calendar days
before month-end). The defaults are 95% and 99% confidence. Results include a non-negative loss
fraction and a CAD amount scaled by the final observed portfolio value:

```python
from portfolio_risk.var import calculate_historical_var, calculate_monte_carlo_var

historical = calculate_historical_var(portfolio)
simulation = calculate_monte_carlo_var(portfolio)  # 100,000 scenarios; seed 42
for estimate in historical.estimates:
    print(estimate.confidence_level, estimate.loss_fraction, estimate.loss_amount)
```

Historical VaR uses linearly interpolated simple-return quantiles. Monte Carlo VaR fits a normal
distribution to monthly log returns, simulates one-month returns and converts them back to
simple returns. A VaR of zero means the selected return quantile is a gain, not that risk is
absent. These methods and their limitations are documented in the
[IT-04 methodology and validation record](docs/iterations/IT-04_value_at_risk.md).

## IT-05 exposures and stress tests

The supported top-level exposure summary reports the approved 60% XEQT.TO equity and 40%
ZAG.TO fixed-income weights against the latest observed portfolio value. Detailed sectors,
underlying currency exposures and interest-rate sensitivity are explicitly unavailable without
reliable holdings or duration data. Hypothetical direct ETF return shocks can be applied without
intra-scenario rebalancing:

```python
from portfolio_risk.stress import (
    calculate_exposure_summary,
    calculate_stress_scenario,
)

exposures = calculate_exposure_summary(portfolio)
scenario = calculate_stress_scenario(
    portfolio,
    scenario_name="combined_down_20_5",
    asset_shocks={"XEQT.TO": -0.20, "ZAG.TO": -0.05},
)
print(scenario.loss_fraction, scenario.loss_amount, scenario.stressed_value)
```

These are assumed one-period shocks, not forecasts or investment advice. Methodology, integration
results, tests and limitations are recorded in the
[IT-05 methodology and validation record](docs/iterations/IT-05_exposures_and_stress.md).
