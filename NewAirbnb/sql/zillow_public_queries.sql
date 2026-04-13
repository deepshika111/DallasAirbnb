-- SQLite queries for the Zillow public monthly Dallas market workflow.

-- 1. Latest month snapshot
SELECT *
FROM dallas_market_monthly
ORDER BY date DESC
LIMIT 1;

-- 2. Last 24 months of rent and home values
SELECT
    date,
    ROUND(zori, 2) AS zori,
    ROUND(zhvi, 2) AS zhvi,
    ROUND(annual_rent_to_value_pct, 3) AS annual_rent_to_value_pct
FROM dallas_market_monthly
ORDER BY date DESC
LIMIT 24;

-- 3. YoY growth rates
SELECT
    date,
    ROUND(zori_yoy_pct, 3) AS zori_yoy_pct,
    ROUND(zhvi_yoy_pct, 3) AS zhvi_yoy_pct,
    ROUND(inventory_yoy_pct, 3) AS inventory_yoy_pct,
    ROUND(sales_count_yoy_pct, 3) AS sales_count_yoy_pct
FROM dallas_market_monthly
WHERE zori_yoy_pct IS NOT NULL
ORDER BY date DESC
LIMIT 24;

-- 4. Average annual rent-to-value ratio by calendar year
SELECT
    SUBSTR(date, 1, 4) AS year,
    ROUND(AVG(annual_rent_to_value_pct), 3) AS avg_annual_rent_to_value_pct
FROM dallas_market_monthly
WHERE annual_rent_to_value_pct IS NOT NULL
GROUP BY SUBSTR(date, 1, 4)
ORDER BY year DESC;
