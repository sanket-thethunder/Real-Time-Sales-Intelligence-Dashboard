from pathlib import Path
import sqlite3

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"


QUERIES = {
    "revenue_by_region_category_month": """
        SELECT
            month,
            region,
            category,
            ROUND(SUM(revenue), 2) AS revenue,
            ROUND(SUM(gross_margin), 2) AS gross_margin,
            COUNT(DISTINCT order_id) AS orders,
            SUM(quantity) AS units_sold
        FROM sales_clean
        GROUP BY month, region, category
        ORDER BY month, revenue DESC;
    """,
    "promotion_effectiveness_sql": """
        SELECT
            category,
            is_promo_order,
            COUNT(DISTINCT order_id) AS orders,
            ROUND(SUM(revenue), 2) AS revenue,
            SUM(quantity) AS units_sold,
            ROUND(AVG(discount_pct * 100), 2) AS avg_discount_pct,
            ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2) AS aov,
            ROUND(SUM(gross_margin) / SUM(revenue) * 100, 2) AS gross_margin_pct
        FROM sales_clean
        GROUP BY category, is_promo_order
        ORDER BY category, is_promo_order DESC;
    """,
    "fastest_growing_cities_2025": """
        SELECT
            year,
            city,
            region,
            ROUND(revenue, 2) AS revenue,
            ROUND(yoy_revenue_growth * 100, 2) AS yoy_growth_pct
        FROM city_yoy_growth
        WHERE year = 2025
        ORDER BY yoy_revenue_growth DESC
        LIMIT 15;
    """,
    "declining_products_2025": """
        SELECT
            year,
            product_id,
            product_name,
            category,
            ROUND(revenue, 2) AS revenue,
            ROUND(yoy_revenue_growth * 100, 2) AS yoy_growth_pct,
            product_status
        FROM product_yoy_growth
        WHERE year = 2025
        ORDER BY yoy_revenue_growth ASC
        LIMIT 15;
    """,
}


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    tables = {
        "sales_clean": pd.read_csv(PROCESSED_DIR / "sales_clean.csv"),
        "city_yoy_growth": pd.read_csv(PROCESSED_DIR / "city_yoy_growth.csv"),
        "product_yoy_growth": pd.read_csv(PROCESSED_DIR / "product_yoy_growth.csv"),
        "inventory_turnover": pd.read_csv(PROCESSED_DIR / "inventory_turnover.csv"),
    }

    with sqlite3.connect(":memory:") as conn:
        for name, df in tables.items():
            df.to_sql(name, conn, index=False, if_exists="replace")
        for name, query in QUERIES.items():
            result = pd.read_sql_query(query, conn)
            result.to_csv(REPORT_DIR / f"{name}.csv", index=False)
            print(f"\n{name}")
            print(result.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
