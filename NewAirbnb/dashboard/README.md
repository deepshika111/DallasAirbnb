# Zillow Dashboard Guide

## Primary Dashboard
The local interactive dashboard for this project is Streamlit:

- App: [zillow_streamlit_app.py](zillow_streamlit_app.py)
- Source data: [data/zillow_public/clean/dallas_market_monthly.csv](../data/zillow_public/clean/dallas_market_monthly.csv)
- Summary metrics: [data/zillow_public/clean/summary_metrics.json](../data/zillow_public/clean/summary_metrics.json)

Run it with:

```bash
cd <project-root>
python -m streamlit run dashboard/zillow_streamlit_app.py --server.headless true --server.port 8501
```

## Power BI / Tableau Inputs
If you want to build the same story in Power BI or Tableau, use either:

- [data/zillow_public/clean/dallas_market_monthly.csv](../data/zillow_public/clean/dallas_market_monthly.csv)
- [zillow_dallas_market.db](../zillow_dallas_market.db), table `dallas_market_monthly`

## Suggested Dashboard Views
1. KPI cards
   Show latest `zori`, `zhvi`, `inventory`, and `sales_count_now`
2. Trend chart
   Plot `zori` over time
3. Comparative trend chart
   Plot indexed `zori` and `zhvi` together
4. Growth chart
   Plot `zori_yoy_pct`, `zhvi_yoy_pct`, `inventory_yoy_pct`, and `sales_count_yoy_pct`
5. Market efficiency chart
   Plot `annual_rent_to_value_pct` by month

## Filters
- Date range
- Metric selector
- YoY growth toggle

## Important Scope Note
This is a Zillow public monthly Dallas metro dashboard focused on metro-level market trends.
