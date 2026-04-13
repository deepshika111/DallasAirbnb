# Zillow Project Roadmap

## Phase 1
Download the official Zillow Research public CSVs for Dallas metro market analysis:

- ZORI
- ZHVI
- Inventory
- Sales Count Nowcast

## Phase 2
Run the Python build in [scripts/build_zillow_public_project.py](scripts/build_zillow_public_project.py) to:

- download the raw Zillow files
- isolate the Dallas metro row
- reshape each dataset into a monthly time series
- merge them into one clean market table
- calculate YoY growth rates
- calculate the annual rent-to-value ratio
- export CSV, SQLite, Excel, and charts

## Phase 3
Use [sql/zillow_public_queries.sql](sql/zillow_public_queries.sql) to answer:

- What is the latest market snapshot?
- How have rent and home values moved over the last 24 months?
- What do the YoY growth rates look like?
- How has the rent-to-value ratio changed by year?

## Phase 4
Use [r_analysis/zillow_statistical_analysis.R](r_analysis/zillow_statistical_analysis.R) for:

- OLS regression on Dallas rent levels
- correlation testing between rent and home values
- trend modeling across months
- indexed visualization of rent versus home value growth

## Phase 5
Use [excel/zillow_dallas_market_report.xlsx](excel/zillow_dallas_market_report.xlsx) as the spreadsheet deliverable for:

- headline summary metrics
- monthly market table
- chart output for business review

## Phase 6
Use [dashboard/zillow_streamlit_app.py](dashboard/zillow_streamlit_app.py) for an interactive dashboard, or connect the same clean outputs to Power BI or Tableau.
