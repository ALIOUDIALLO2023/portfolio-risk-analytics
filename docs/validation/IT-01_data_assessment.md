# IT-01 - Source data assessment

- **Ticket:** [TICKET-IT01-001](../tickets/TICKET-IT01-001.md)
- **Diagnostic date:** December 11, 2026
- **Status:** Validated for the checks and limits described below
- **Input:** Project 1 `data/processed/market_indicators.parquet`
- **SHA-256:** `418f0b61fd82967603d7158120dbdac6e8d416cc9e34f694e73c7c9796d906f1`
- **Input modification time:** December 8, 2026, 05:05:00 UTC
- **Date convention:** UTC for all dates shown below

The hash identifies the specific local file assessed. Results must be rechecked if the file changes.

## Input and conventions

The schema includes `date` (`TIMESTAMPTZ_NS`), `symbol`, `name`, `currency`, `source`, OHLC prices, volume, FRED fields and calculated indicators including `simple_return` and `log_return`. The source pipeline downloads Yahoo Finance data through `yfinance` with `auto_adjust=True`. Adjustments and corrections depend on the provider; adjusted prices do not by themselves establish that the series is a perfect total-return measure.

Project 1 calculates each asset's simple return as `close / previous_available_close - 1`, independently by symbol. Thus returns on the same date may cover different intervals. Project 1 incorporates FRED DGS10 and uses it as an approximation in its `risk_free_daily` field; its suitability for a CAD portfolio has not been established.

Sources in Project 1, pinned to the reviewed commit: [ingestion code](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/blob/71cb4ad6f84617d987d755fe80fdb3d72e820a74/src/ingest_market_data.py), [indicator calculation](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/blob/71cb4ad6f84617d987d755fe80fdb3d72e820a74/src/compute_indicators.py), and [source and financial assumptions](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/blob/71cb4ad6f84617d987d755fe80fdb3d72e820a74/docs/observabilite_et_sources.md). This commit identifies the reviewed source files; it does not establish which pipeline run produced the assessed data.

## Coverage and quality

| Measure | Result |
|---|---:|
| Rows | 17,410 |
| Assets | 10 |
| Distinct timestamps | 1,777 |
| Missing `close` values | 0 |
| Duplicate date-symbol groups | 0 |
| Missing simple returns | 10, all on the first observation per asset |

| Assets | Currency | Rows per asset | First date | Last date | Missing close / return per asset |
|---|---|---:|---|---|---|
| RY.TO, SHOP.TO, TD.TO, VCN.TO, XEQT.TO, XIU.TO, XQQ.TO, ZAG.TO | CAD | 1,741 | 2020-01-02 | 2026-12-07 | 0 / 1 |
| SPY, TLT | USD | 1,741 | 2020-01-02 | 2026-12-04 | 0 / 1 |

The eight CAD assets share the same 1,741 observed UTC dates. This does not prove that the dataset includes every expected market session.

For RY.TO and SPY, 1,705 dates are common, 36 appear only for RY.TO, and 36 only for SPY. On 67 common dates, the previous available observation dates differ. For example, on January 21, 2020, RY.TO's previous observation is January 20, while SPY's is January 17. Combining the already-calculated returns without an interval policy would therefore be misleading.

## Weekday and calendar assessment

For the CAD group, the numbers of weekdays without an observation within the observed overall range are:

| Year | Missing weekdays | Missing dates, in MM-DD format | TMX evidence |
|---|---:|---|---|
| 2020 | 9 | 02-17, 04-10, 05-18, 07-01, 08-03, 09-07, 10-12, 12-25, 12-28 | [Family Day](https://www.tsx.com/en/news?id=735); [operational notices](https://www.tsx.com/en/trading/toronto-stock-exchange/trading-notices/archives-operational-notices/2020) |
| 2021 | 10 | 01-01, 02-15, 04-02, 05-24, 07-01, 08-02, 09-06, 10-11, 12-27, 12-28 | [2021 schedule](https://www.tsx.com/en/resource/2428), [year-end closure notice](https://www.tsx.com/en/news?id=870&year=2021) |
| 2022 | 10 | 01-03, 02-21, 04-15, 05-23, 07-01, 08-01, 09-05, 10-10, 12-26, 12-27 | [2022 schedule](https://www.tsx.com/en/resource/2750), [year-end closure notice](https://www.tsx.com/en/news?id=931&year=2022) |
| 2023 | 10 | 01-02, 02-20, 04-07, 05-22, 07-03, 08-07, 09-04, 10-09, 12-25, 12-26 | [2023 schedule](https://www.tsx.com/en/resource/2915), [year-end closure notice](https://investors.tmx.com/English/News--Events/news/news-details/2023/TMX-Group-Holiday-Operating-Schedule/default.aspx) |
| 2024 | 10 | 01-01, 02-19, 03-29, 05-20, 07-01, 08-05, 09-02, 10-14, 12-25, 12-26 | [2024 schedule](https://www.tsx.com/en/resource/3086) |
| 2025 | 10 | 01-01, 02-17, 04-18, 05-19, 07-01, 08-04, 09-01, 10-13, 12-25, 12-26 | [2025 schedule](https://www.tsx.com/en/resource/3243/), [year-end closure notice](https://www.tsx.com/en/news?id=1134&year=2025) |
| 2026 | 8 | 01-01, 02-16, 04-03, 05-18, 07-01, 08-03, 09-07, 10-12 | [2026 schedule](https://www.tsx.com/en/resource/3407/) |

The 67 missing weekdays were compared with the dated TMX Canadian holiday and closure information linked above. For 2020, the archive supplies individual notices for each holiday except Family Day, which is linked separately. For 2021–2026, the annual schedules and year-end notices supply the dated holiday information; banking-only and US-only holidays were not treated as Canadian equity closures.

The comparison produced **zero unmatched missing weekdays** and **zero listed closure dates with an observed CAD date** within the assessed range. The 2020 and 2026 lists are partial years because the assessed range runs from January 2, 2020 through December 7, 2026.

This is a manual reconciliation of observed weekday gaps against official published holidays, not an independently validated exchange-session calendar. It does not prove that the provider's data is error-free, that every exceptional closure was recorded by these documents, or that coverage outside the observed range is complete.

## Quarantined rows

The existing Project 1 quality report, generated December 8, 2026 at 05:04:58 UTC, reports 17,412 raw rows, 17,410 valid rows and two rejected rows. The current quarantine file contains SPY and TLT for December 7, 2026; all four OHLC fields are missing while volume is present. This is consistent with the reported counts and with the Project 1 validation rules, but file timestamps and counts alone do not prove that the quarantine, report and input belong to the same run. The cause of the missing prices is unknown; do not silently repair them.

## Reproduction procedure

From the general workspace directory, use the existing Project 1 Python environment and DuckDB. This procedure only reads source files. Compare the printed SHA-256 with the value above before comparing results. Compare the printed missing weekday dates with the dated TMX sources and table above; the procedure does not download or validate the calendars automatically.

```powershell
@'
from pathlib import Path
import hashlib
import duckdb

root = Path("01_Pipeline_Donnees_Financieres")
path = root / "data" / "processed" / "market_indicators.parquet"
with path.open("rb") as stream:
    print("SHA-256:", hashlib.file_digest(stream, "sha256").hexdigest())

con = duckdb.connect()
con.execute("SET TimeZone = 'UTC'")
escaped = path.resolve().as_posix().replace("'", "''")
con.execute(f"CREATE TEMP VIEW data AS SELECT * FROM read_parquet('{escaped}')")

queries = {
    "Schema": "DESCRIBE SELECT * FROM data",
    "Summary": """
        SELECT COUNT(*) AS rows, COUNT(DISTINCT symbol) AS assets,
               COUNT(DISTINCT date) AS dates, MIN(date) AS first_date,
               MAX(date) AS last_date,
               COUNT(*) FILTER (WHERE close IS NULL) AS missing_close
        FROM data
    """,
    "Assets": """
        SELECT symbol, currency, COUNT(*) AS rows,
               CAST(MIN(date) AS DATE) AS first_date,
               CAST(MAX(date) AS DATE) AS last_date,
               COUNT(*) FILTER (WHERE close IS NULL) AS missing_close,
               COUNT(*) FILTER (WHERE simple_return IS NULL) AS missing_return
        FROM data GROUP BY symbol, currency ORDER BY symbol
    """,
    "Missing returns": """
        SELECT symbol, CAST(date AS DATE) AS missing_date,
               CAST(first_date AS DATE) AS first_date
        FROM (
            SELECT *, MIN(date) OVER (PARTITION BY symbol) AS first_date
            FROM data
        ) WHERE simple_return IS NULL ORDER BY symbol, date
    """,
    "Duplicate groups": """
        SELECT COUNT(*) AS duplicate_groups FROM (
            SELECT date, symbol FROM data GROUP BY date, symbol HAVING COUNT(*) > 1
        )
    """,
    "CAD date coverage": """
        SELECT assets_present, COUNT(*) AS dates, MIN(jour) AS first_date,
               MAX(jour) AS last_date
        FROM (
            SELECT CAST(date AS DATE) AS jour, COUNT(DISTINCT symbol) AS assets_present
            FROM data WHERE currency = 'CAD' GROUP BY jour
        ) GROUP BY assets_present ORDER BY assets_present
    """,
    "Missing CAD weekdays": """
        WITH observed AS (
            SELECT DISTINCT CAST(date AS DATE) AS jour FROM data WHERE currency = 'CAD'
        ), bounds AS (
            SELECT MIN(jour) AS start_date, MAX(jour) AS end_date FROM observed
        ), weekdays AS (
            SELECT CAST(d AS DATE) AS jour
            FROM bounds, generate_series(start_date, end_date, INTERVAL 1 DAY) AS g(d)
        )
        SELECT weekdays.jour FROM weekdays LEFT JOIN observed USING (jour)
        WHERE observed.jour IS NULL AND DAYOFWEEK(weekdays.jour) BETWEEN 1 AND 5
        ORDER BY weekdays.jour
    """,
    "RY and SPY dates": """
        WITH dates AS (
            SELECT CAST(date AS DATE) AS jour, symbol FROM data
            WHERE symbol IN ('RY.TO', 'SPY')
        ), coverage AS (
            SELECT jour, COUNT(*) AS n,
                   COUNT(*) FILTER (WHERE symbol = 'RY.TO') AS ry
            FROM dates GROUP BY jour
        )
        SELECT COUNT(*) FILTER (WHERE n = 2) AS common_dates,
               COUNT(*) FILTER (WHERE n = 1 AND ry = 1) AS ry_only,
               COUNT(*) FILTER (WHERE n = 1 AND ry = 0) AS spy_only
        FROM coverage
    """,
    "RY and SPY previous-date differences": """
        WITH observations AS (
            SELECT symbol, CAST(date AS DATE) AS jour,
                   LAG(CAST(date AS DATE)) OVER (
                       PARTITION BY symbol ORDER BY date
                   ) AS previous_date
            FROM data WHERE symbol IN ('RY.TO', 'SPY')
        )
        SELECT COUNT(*) AS different_previous_dates
        FROM observations ry JOIN observations spy ON ry.jour = spy.jour
        WHERE ry.symbol = 'RY.TO' AND spy.symbol = 'SPY'
          AND ry.previous_date <> spy.previous_date
    """,
}

for title, query in queries.items():
    print(f"\n{title}:")
    print(con.execute(query).fetchdf().to_string(index=False))

quarantine = root / "data" / "quarantine" / "daily_market_rejected.parquet"
print("\nCurrent quarantine file:")
if quarantine.exists():
    print(con.execute("""
        SELECT CAST(date AS DATE) AS jour, symbol, open, high, low, close, volume
        FROM read_parquet(?) ORDER BY date, symbol
    """, [str(quarantine)]).fetchdf().to_string(index=False))
else:
    print("Not found; no conclusion about rejected rows can be drawn.")
con.close()
'@ | .\.venv\Scripts\python.exe -
```

The quarantine file can be stale and is not identified by the market indicators hash. Check the generation date of `reports/market_quality_latest.json` and source pipeline records separately before attributing artifacts to a specific run.

## Handoff and unresolved items

- Recheck historical and exceptional closures against an independently maintained exchange-session calendar if a stronger completeness guarantee is needed.
- Investigate the missing SPY and TLT prices if those assets are selected; do not infer their cause from volume.
- Select and approve the portfolio in TICKET-IT01-002; no asset selection or rebalancing convention is approved by this assessment.
- Define interval alignment and missing-data treatment in TICKET-IT01-003, especially if multiple market calendars are included.
