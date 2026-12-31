# Iteration Plan - BI and Risk Analytics

## 1. Objective

Use the data produced by Project 1 to build a reproducible analysis of a reference portfolio's performance and risk, then present the results in Power BI.

The project should make its results, assumptions, and limitations understandable. It is an analytical and educational demonstration, not investment advice.

## 2. Scope and principles

- Reuse validated Project 1 data without rebuilding its ingestion pipeline.
- Define a hypothetical portfolio, its universe, weights, currency, and rebalancing rules before performing calculations.
- Separate reference financial calculations, data preparation, and Power BI presentation.
- Document sources, conventions, the analysis period, limitations, and significant decisions.
- Verify calculations against known examples and retain validation evidence.
- Make the workflow executable locally and explain its prerequisites without assuming local data is version-controlled.
- Do not present a measure or exposure as reliable when the required data is unavailable.

The portfolio composition and precise financial parameters will be proposed and approved during the relevant iterations. Starting with CAD-only assets is an option to avoid an undocumented currency conversion.

## 3. Starting point

The [source data assessment](../validation/IT-01_data_assessment.md), validated on December 11, 2026, for `01_Pipeline_Donnees_Financieres/data/processed/market_indicators.parquet` reported:

- 17,410 rows, 10 assets, and 1,777 distinct dates, from January 2, 2020, to December 7, 2026;
- 1,741 rows per asset, with no missing `close` prices and no duplicate date-symbol groups;
- one missing `simple_return` per asset, each on its first observation;
- different end dates: December 7 for CAD assets and December 4 for the two USD assets.

These observations describe the identified local file and do not guarantee the quality of all data. The assessment documents differences between asset calendars and return intervals; the portfolio and alignment rules were subsequently approved in IT-01.

## 4. Overall plan

| ID | Objective | Main deliverable | Exit criterion | Dependencies | Status |
|---|---|---|---|---|---|
| IT-01 | Define the portfolio and assess data quality | Diagnostic and reference portfolio conventions | Universe, usable data, and handling rules approved | Project 1 data | Validated |
| IT-02 | Build the reference portfolio | Return and simulated value series at observed valuations | Calculations and rebalancing verified against known cases | IT-01 | Validated |
| IT-03 | Measure performance and risk | Return, volatility, drawdown, and Sharpe indicators | Methods documented and results tested | IT-02 | Validated |
| IT-04 | Estimate loss risk | Historical and simulation-based VaR | Estimates reproducible, tested, and accompanied by their limitations | IT-02 | Validated |
| IT-05 | Analyze exposures and stress scenarios | Exposure analyses and stress tests | Assumptions and results traceable; unavailable data disclosed | IT-01, IT-02 | Validated |
| IT-06 | Prepare the BI data model | Datasets and data dictionary for Power BI | Schemas and totals consistent with reference calculations | IT-02 to IT-05 | Planned |
| IT-07 | Build the Power BI dashboard | Interactive report and semantic model | Visuals and filters verified and figures reconciled with references | IT-06 | Planned |
| IT-08 | Strengthen and present the project | Documentation, final validation, and demonstration | Reproducible workflow and documented residual limitations | IT-01 to IT-07 | Planned |

Dependencies identify the deliverables required to validate each iteration. Preparing an iteration in parallel is permitted when it does not undermine validated results.

## 5. Scope and acceptance criteria

### IT-01 - Portfolio definition and data assessment

**Objective:** define a usable hypothetical portfolio and assess its data before aggregation.

**Planned work:**
- Choose assets, weights, base currency, and analysis period.
- Check the schema, dates, duplicates, prices, and missing returns.
- Compare dates across assets and specify how missing days and differing calendars are handled.
- Document the source file or table, its provenance and freshness, and assumptions about adjusted prices.
- Decide on the rebalancing convention and rules for incomplete data; distinguish these rules from observed results.

**Exit criteria:**
- [x] The portfolio, its weights, and their sum are documented and approved.
- [x] Coverage and anomalies for the selected assets are measured, with diagnostic evidence.
- [x] Data selection and alignment rules are explicit; no implicit filling is used.
- [x] Limitations and residual risks are recorded.

### IT-02 - Portfolio returns and value

**Objective:** produce a reference series at observed valuations using the conventions approved in IT-01.

**Planned work:** prepare aligned returns, apply the selected weights and rebalancing rules, and calculate a simulated value from a documented initial value.

**Detailed scope and tickets:** see [IT-02 portfolio returns and value](IT-02_portfolio_returns_and_value.md).

**Exit criteria:**
- [x] Returns and cumulative value match manually calculated examples.
- [x] Tests cover invalid weights, missing values, and the selected rebalancing rule.
- [x] The period, observation count, and exclusions are traceable.
- [x] Result generation is documented and reproducible.

Evidence and limitations: [IT-02 validation report](../validation/IT-02_validation.md).

### IT-03 - Performance and risk indicators

**Objective:** calculate the portfolio's main performance and risk measures.

**Planned work:** cumulative and annualized return, annualized volatility, drawdown and maximum drawdown, Sharpe ratio, and rolling volatility if selected.

**Results and handoff:** see [IT-03 performance and risk](IT-03_performance_and_risk.md) and [IT03-005](../tickets/TICKET-IT03-005.md). The owner accepted the conventions and indicator results, PR #12 was merged, and hosted CI passed on the merge commit.

**Exit criteria:**
- [x] Formulas, periods, frequencies, and annualization conventions are documented.
- [x] The risk-free rate used for Sharpe is justified, particularly for its currency and horizon, and its availability is verified.
- [x] Tests cover simple series and cases where an indicator cannot be calculated.
- [x] Results are accompanied by their period and interpretative limitations.

### IT-04 - Value at Risk

**Objective:** estimate historical and simulation-based VaR for the portfolio.

**Planned work:** define the simulation method, window, horizon, confidence levels, and sign convention; produce the corresponding estimates.

**Exit criteria:**
- [ ] Parameters and assumptions for both methods, including input data, are explicit.
- [ ] Simulation is reproducible with a documented seed.
- [ ] Tests on controlled examples verify quantiles, conventions, and insufficient or invalid inputs.
- [ ] Limitations are documented, including the fact that VaR does not describe the magnitude of losses beyond the threshold.

### IT-05 - Exposures and stress tests

**Objective:** understand portfolio composition and explore adverse scenarios.

**Planned work:** analyze available exposures by asset and asset class; assess sector exposure when sufficiently reliable data allows; define and apply explicit scenarios.

**Exit criteria:**
- [ ] Classifications and their sources are documented, and exposures are reconciled with portfolio weights.
- [ ] An ETF's sector exposure is not treated as exposure to a single sector: it is calculated using reliable holdings data or marked unavailable.
- [ ] Each scenario specifies shocks, affected assets, the calculation method, and assumptions.
- [ ] Scenarios are verified against simple cases; an interest-rate shock is applied to bonds only with an appropriate method and data, otherwise the limitation is disclosed.

### IT-06 - BI data preparation

**Objective:** provide Power BI with understandable data consistent with the reference calculations.

**Planned work:** choose a reproducible exchange format and mechanism, define the required fact and dimension tables, and document fields and relationships.

**Exit criteria:**
- [ ] Schema, granularity, keys, units, and sources are documented.
- [ ] Checks detect duplicates, missing required values, and applicable relationship inconsistencies.
- [ ] Exported figures match results validated in IT-02 to IT-05.
- [ ] Generation and loading instructions are verified.

### IT-07 - Power BI dashboard

**Objective:** present results clearly and interactively.

**Planned work:** create portfolio summary, risk analysis, and scenario views, with appropriate filters and accessible definitions.

**Exit criteria:**
- [ ] The model, relationships, and filters are documented and verified.
- [ ] Displayed indicators are reconciled with reference results for defined cases, including after filtering.
- [ ] Dates, units, assumptions, and limitations needed for interpretation are visible or accessible in the report.
- [ ] Opening and refreshing the report are verified in an available Power BI environment; prerequisites are documented.

### IT-08 - Reliability and presentation

**Objective:** deliver a usable, reproducible, and transparent demonstration.

**Planned work:** run end-to-end validations, complete the user guide, collect evidence, and present results and limitations.

**Exit criteria:**
- [ ] Relevant tests pass and their results are recorded; any remaining limitation or anomaly is explained.
- [ ] The workflow from Project 1 data to the report is documented and replayed under the available conditions.
- [ ] The final report presents methods, results, limitations, and recommendations proportionate to the data.
- [ ] A demonstration and portfolio or CV description are prepared without inventing numerical results.

## 6. Cross-cutting dependencies and risks

- **Project 1 data:** coverage can change on each refresh; retain the period and data version or identification used for each validation.
- **Calendars and missing dates:** simply matching dates may exclude observations or change returns; every rule must be explicit and tested.
- **Currencies:** mixing CAD and USD without exchange rates and a conversion convention distorts results in the portfolio currency.
- **Returns and the risk-free rate:** adjusted-price and rate conventions must be checked; a ten-year rate series is not automatically an appropriate daily risk-free rate.
- **ETFs and bonds:** sector exposure and interest-rate sensitivity require additional data; do not imply precision that is not supported.
- **VaR and stress:** results depend heavily on data, parameters, and assumptions; they do not predict every future loss.
- **Power BI:** verify installation, licensing, and refresh or sharing capabilities before promising publication.
- **Reproducibility:** local data files may not be tracked by Git; document how to regenerate them and use synthetic data for automated tests where possible.

## 7. Organization and validation

For each iteration:

1. Write its iteration document: business objective, scope, dependencies, risks, and acceptance criteria.
2. Create the required tickets, each linked to the iteration and containing criteria, tests, and expected results.
3. Perform the work, document decisions, and test relevant cases.
4. Retain evidence: commands, results, data, or screenshots as appropriate to the deliverable.
5. Write the validation report, record limitations, and decide on next steps before closing the iteration.

**Statuses:** `Planned`, `In progress`, `In validation`, `Validated`, `Blocked`, `Cancelled`. An iteration moves to `Validated` only after all applicable criteria have been verified and results documented. Dates and durations will be set during the planning of each iteration.

**Next step:** complete the Git and GitHub setup before proceeding to TICKET-IT01-002 and obtaining approval of the portfolio choices.
