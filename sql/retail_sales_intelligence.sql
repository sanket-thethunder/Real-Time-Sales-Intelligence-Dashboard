-- PostgreSQL retail sales intelligence queries.
-- Tables expected:
-- sales_clean, inventory_turnover, promotions

-- 1. Executive revenue, margin, GMV, AOV
SELECT
    ROUND(SUM(revenue)::numeric, 2) AS gmv,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units_sold,
    ROUND((SUM(revenue) / COUNT(DISTINCT order_id))::numeric, 2) AS aov,
    ROUND(SUM(gross_margin)::numeric, 2) AS gross_margin,
    ROUND((SUM(gross_margin) / NULLIF(SUM(revenue), 0) * 100)::numeric, 2) AS gross_margin_pct
FROM sales_clean;

-- 2. Revenue by region, category, month
SELECT
    month,
    region,
    category,
    ROUND(SUM(revenue)::numeric, 2) AS revenue,
    ROUND(SUM(gross_margin)::numeric, 2) AS gross_margin,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units_sold
FROM sales_clean
GROUP BY month, region, category
ORDER BY month, revenue DESC;

-- 3. YoY growth per product
WITH yearly_product AS (
    SELECT
        year,
        product_id,
        product_name,
        category,
        SUM(revenue) AS revenue,
        SUM(quantity) AS units_sold
    FROM sales_clean
    GROUP BY year, product_id, product_name, category
),
growth AS (
    SELECT
        *,
        LAG(revenue) OVER (PARTITION BY product_id ORDER BY year) AS previous_year_revenue
    FROM yearly_product
)
SELECT
    year,
    product_id,
    product_name,
    category,
    ROUND(revenue::numeric, 2) AS revenue,
    units_sold,
    ROUND(((revenue - previous_year_revenue) / NULLIF(previous_year_revenue, 0) * 100)::numeric, 2) AS yoy_growth_pct
FROM growth
ORDER BY year DESC, yoy_growth_pct ASC NULLS LAST;

-- 4. Inventory turnover and sell-through rate
SELECT
    month,
    product_id,
    product_name,
    category,
    units_sold,
    opening_stock_units,
    closing_stock_units,
    ROUND(inventory_turnover_rate::numeric, 2) AS inventory_turnover_rate,
    ROUND((sell_through_rate * 100)::numeric, 2) AS sell_through_pct
FROM inventory_turnover
ORDER BY inventory_turnover_rate DESC;

-- 5. Promotion effectiveness
SELECT
    category,
    is_promo_order,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(revenue)::numeric, 2) AS revenue,
    SUM(quantity) AS units_sold,
    ROUND(AVG(discount_pct * 100)::numeric, 2) AS avg_discount_pct,
    ROUND((SUM(revenue) / COUNT(DISTINCT order_id))::numeric, 2) AS aov,
    ROUND((SUM(gross_margin) / NULLIF(SUM(revenue), 0) * 100)::numeric, 2) AS gross_margin_pct
FROM sales_clean
GROUP BY category, is_promo_order
ORDER BY category, is_promo_order DESC;

-- 6. Cities growing fastest and cities losing momentum
WITH city_year AS (
    SELECT
        year,
        city,
        region,
        SUM(revenue) AS revenue
    FROM sales_clean
    GROUP BY year, city, region
),
city_growth AS (
    SELECT
        *,
        LAG(revenue) OVER (PARTITION BY city ORDER BY year) AS previous_year_revenue
    FROM city_year
)
SELECT
    year,
    city,
    region,
    ROUND(revenue::numeric, 2) AS revenue,
    ROUND(((revenue - previous_year_revenue) / NULLIF(previous_year_revenue, 0) * 100)::numeric, 2) AS yoy_growth_pct
FROM city_growth
WHERE year = 2025
ORDER BY yoy_growth_pct DESC;
