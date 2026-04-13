# Dallas Zillow Market Analysis

## Overview
This project analyzes the Dallas, Texas metro housing market using Zillow Research public monthly datasets. It rebuilds the market view into a clean analytics workflow with Python, SQL, R, Excel, and Streamlit.

The final deliverable is a Zillow-only repo with:
- a reproducible Python pipeline
- a clean monthly Dallas market dataset
- a SQLite database for SQL analysis
- a formatted Excel report
- a Streamlit dashboard
- an R analysis script for statistical follow-up

## Business Question
How are rent, home values, inventory, and sales momentum changing across the Dallas metro area, and what do those trends suggest about the current market?

## Data Source
Source: Zillow Research public housing data  
Cadence: Monthly  
Coverage in the current build: `2000-01-31` through `2026-02-28`  
Observation count: `314` monthly rows  
Location: Dallas metro

This workflow uses Zillow's public monthly files, so it does not require an API key.

## Final Deliverables
- Clean market table: [data/zillow_public/clean/dallas_market_monthly.csv](data/zillow_public/clean/dallas_market_monthly.csv)
- Summary metrics: [data/zillow_public/clean/summary_metrics.json](data/zillow_public/clean/summary_metrics.json)
- SQLite database: [zillow_dallas_market.db](zillow_dallas_market.db)
- SQL analysis queries: [sql/zillow_public_queries.sql](sql/zillow_public_queries.sql)
- Excel report: [excel/zillow_dallas_market_report.xlsx](excel/zillow_dallas_market_report.xlsx)
- Streamlit dashboard: [dashboard/zillow_streamlit_app.py](dashboard/zillow_streamlit_app.py)
- R script: [r_analysis/zillow_statistical_analysis.R](r_analysis/zillow_statistical_analysis.R)
- Static charts: [figures/zillow_public](figures/zillow_public)

## Latest Dallas Snapshot
Based on the latest built month in this repo, `2026-02-28`:

- ZORI: `1630.373`
- ZHVI: `362141.886`
- Inventory: `30122`
- Sales Count Nowcast: `4872`
- Annual Rent-to-Value Ratio: `5.402%`
- ZORI YoY: `0.154%`
- ZHVI YoY: `-3.810%`

## Key Takeaways
- Dallas rent growth is nearly flat on a year-over-year basis in the latest month.
- Dallas home values are down year over year in the latest Zillow snapshot.
- The repo combines rent, home values, inventory, and sales activity into one monthly market table for analysis and dashboarding.
- The project is best suited for metro-level trend analysis, not property-level nightly pricing.

## What Was Built
### Python pipeline
The Python build script:
- downloads official Zillow public CSVs
- filters the Dallas metro row
- reshapes each dataset into a monthly time series
- merges them into one clean table
- calculates YoY growth metrics
- calculates the annual rent-to-value ratio
- exports CSV, SQLite, Excel, and charts

Main script: [scripts/build_zillow_public_project.py](scripts/build_zillow_public_project.py)

### SQL layer
SQLite is used as the queryable analytics layer. The SQL pack includes:
- latest market snapshot query
- recent rent and home-value trend query
- YoY growth query
- annual rent-to-value summary query

SQL file: [sql/zillow_public_queries.sql](sql/zillow_public_queries.sql)

### R analysis
The R script supports additional statistical work on the final Dallas market table, including:
- OLS regression
- trend modeling
- rent vs home value correlation testing
- indexed growth plotting

R file: [r_analysis/zillow_statistical_analysis.R](r_analysis/zillow_statistical_analysis.R)

### Excel report
The project includes a ready-to-open Excel workbook for quick review and presentation.

Workbook: [excel/zillow_dallas_market_report.xlsx](excel/zillow_dallas_market_report.xlsx)

### Streamlit dashboard
The Streamlit app provides an interactive local dashboard with:
- KPI cards
- rent and home-value trend views
- indexed growth comparisons
- rent-to-value trend analysis
- YoY market panels

App file: [dashboard/zillow_streamlit_app.py](dashboard/zillow_streamlit_app.py)

## Tech Stack
- Python
- SQL
- R
- Excel
- Streamlit

Power BI and Tableau are not included as native project files, but the generated CSV and SQLite outputs can be connected directly if needed.

## How To Run
Install dependencies:

```bash
cd <project-root>
pip install -r requirements.txt
```

Rebuild the Dallas Zillow market dataset and outputs:

```bash
cd <project-root>
python scripts/build_zillow_public_project.py
```

Launch the Streamlit dashboard:

```bash
cd <project-root>
python -m streamlit run dashboard/zillow_streamlit_app.py --server.headless true --server.port 8501
```

Run the SQL queries:

```bash
sqlite3 zillow_dallas_market.db < sql/zillow_public_queries.sql
```

Run the R analysis:

```bash
cd <project-root>
Rscript r_analysis/zillow_statistical_analysis.R
```

## Example Visuals
![Dallas ZORI Trend](figures/zillow_public/dallas_zori_trend.png)
![Dallas ZHVI Trend](figures/zillow_public/dallas_zhvi_trend.png)
![Dallas Rent vs Value Growth](figures/zillow_public/dallas_rent_vs_value_growth.png)

## Repo Structure
```text
project-root/
├── README.md
├── ROADMAP.md
├── requirements.txt
├── zillow_dallas_market.db
├── data/
│   └── zillow_public/
│       ├── raw/
│       └── clean/
├── scripts/
│   └── build_zillow_public_project.py
├── sql/
│   └── zillow_public_queries.sql
├── r_analysis/
│   ├── output/
│   └── zillow_statistical_analysis.R
├── excel/
│   └── zillow_dallas_market_report.xlsx
├── figures/
│   └── zillow_public/
└── dashboard/
    ├── README.md
    └── zillow_streamlit_app.py
```

## Limitations
- Zillow public data is monthly, not real-time.
- This is a metro-level Dallas market project, not a property-level listing project.
- The R script is included in the repo, but R must be installed locally to run it.
- Power BI and Tableau are supported as downstream consumers of the outputs, but no native `.pbix` or `.twbx` file is included in this repo.
