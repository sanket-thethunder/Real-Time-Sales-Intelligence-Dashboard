# Real Time Sales Intelligence Dashboard

Live-style retail analytics portfolio project for Walmart Global Tech, Target India, Meesho, Flipkart, Amazon, and retail analytics roles.

## Business problem

A retail company has 3 years of sales data across 50 cities. Leadership needs to know which products are declining, which cities are growing, when promotions work, and where inventory should be allocated.

## What this project shows

- Python data cleaning and retail feature engineering
- PostgreSQL-style SQL analytics
- Revenue by region, category, and month
- YoY growth per product
- Inventory turnover and sell-through analysis
- Promotion effectiveness analysis
- Retail metrics: GMV, AOV, gross margin, sell-through rate
- Power BI-ready CSV outputs
- Live Streamlit dashboard for recruiter/interviewer demos
- One-page business recommendations PDF

## Dataset

This project uses a generated Superstore/Walmart-style retail dataset to exactly match the business case:

- 3 years of daily transactions: 2023 to 2025
- 50 cities
- 4 regions
- 5 retail categories
- 90 products
- Promotions and discounts
- Monthly inventory snapshots

The simulator is included in `src/simulate_sales_data.py`, so the project is reproducible.

## Project structure

```text
data/
  raw/                         Generated source tables
  processed/                   Cleaned dashboard-ready tables
dashboard/
  app.py                       Streamlit live dashboard
powerbi/
  dashboard_spec.md            Power BI page and visual design
reports/
  one_page_business_recommendations.pdf
sql/
  retail_sales_intelligence.sql
src/
  simulate_sales_data.py
  sales_analytics.py
  run_sql_analysis.py
  create_recommendations_pdf.py
```

## How to run

```bash
pip install -r requirements.txt
python src/simulate_sales_data.py
python src/sales_analytics.py
python src/run_sql_analysis.py
python src/create_recommendations_pdf.py
streamlit run dashboard/app.py --server.port 8503
```

## Dashboard pages

- Executive summary: GMV, orders, units sold, AOV, gross margin
- Product performance: top performers and declining products
- Regional growth: city and region growth heatmap
- Forecast and promotions: monthly trend, rolling forecast, promo effectiveness
- Insights: written recommendations and inventory turnover table

## Power BI deployment

Use the CSV files in `data/processed` as Power BI inputs. Publish the report to Power BI Service and add the public report link to this README.

Recommended tables:

- `sales_clean.csv`
- `monthly_region_category.csv`
- `product_yoy_growth.csv`
- `city_yoy_growth.csv`
- `inventory_turnover.csv`
- `promotion_effectiveness.csv`
- `executive_summary.csv`

## Resume bullet

Built a retail sales intelligence project using Python, PostgreSQL-style SQL, and dashboarding to analyze 3 years of sales across 50 cities; created GMV, AOV, margin, YoY product growth, inventory turnover, sell-through, promotion effectiveness, forecasting trend, and executive recommendations for business decision-making.
