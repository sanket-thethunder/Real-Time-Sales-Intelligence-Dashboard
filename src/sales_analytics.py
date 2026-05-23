from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    orders = pd.read_csv(RAW_DIR / "sales_orders.csv", parse_dates=["order_date"])
    inventory = pd.read_csv(RAW_DIR / "inventory_monthly.csv")
    promotions = pd.read_csv(RAW_DIR / "promotions.csv", parse_dates=["promo_date"])

    orders = orders.drop_duplicates("order_id")
    orders["promo_id"] = orders["promo_id"].fillna("")
    orders["gross_margin"] = orders["revenue"] - orders["cost"]
    orders["gross_margin_pct"] = orders["gross_margin"] / orders["revenue"]
    orders["month"] = orders["order_date"].dt.to_period("M").astype(str)
    orders["year"] = orders["order_date"].dt.year
    orders["quarter"] = orders["order_date"].dt.to_period("Q").astype(str)
    orders["is_promo_order"] = orders["promo_id"].ne("")
    orders["aov"] = orders["revenue"]

    monthly = (
        orders.groupby(["month", "year", "region", "category"], as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            gross_margin=("gross_margin", "sum"),
            orders=("order_id", "nunique"),
            units=("quantity", "sum"),
            promo_revenue=("revenue", lambda s: s[orders.loc[s.index, "is_promo_order"]].sum()),
        )
    )
    monthly["gross_margin_pct"] = monthly["gross_margin"] / monthly["revenue"]
    monthly["aov"] = monthly["revenue"] / monthly["orders"]
    monthly["promo_revenue_share"] = monthly["promo_revenue"] / monthly["revenue"]

    product_year = (
        orders.groupby(["year", "product_id", "product_name", "category"], as_index=False)
        .agg(revenue=("revenue", "sum"), units=("quantity", "sum"), gross_margin=("gross_margin", "sum"))
        .sort_values(["product_id", "year"])
    )
    product_year["yoy_revenue_growth"] = product_year.groupby("product_id")["revenue"].pct_change()
    product_year["product_status"] = product_year["yoy_revenue_growth"].apply(
        lambda value: "new_or_base_year"
        if pd.isna(value)
        else ("growing" if value >= 0.10 else ("flat" if value >= -0.05 else "declining"))
    )

    city_growth = (
        orders.groupby(["year", "city", "region"], as_index=False)
        .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"), units=("quantity", "sum"))
        .sort_values(["city", "year"])
    )
    city_growth["yoy_revenue_growth"] = city_growth.groupby("city")["revenue"].pct_change()

    inventory["avg_inventory_units"] = (inventory["opening_stock_units"] + inventory["closing_stock_units"]) / 2
    inventory["inventory_turnover_rate"] = inventory["units_sold"] / inventory["avg_inventory_units"]
    inventory["sell_through_rate"] = inventory["units_sold"] / inventory["opening_stock_units"]

    promo_effectiveness = (
        orders.groupby(["category", "is_promo_order"], as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            revenue=("revenue", "sum"),
            units=("quantity", "sum"),
            gross_margin=("gross_margin", "sum"),
            avg_discount=("discount_pct", "mean"),
        )
    )
    promo_effectiveness["aov"] = promo_effectiveness["revenue"] / promo_effectiveness["orders"]
    promo_effectiveness["gross_margin_pct"] = promo_effectiveness["gross_margin"] / promo_effectiveness["revenue"]

    executive_summary = pd.DataFrame(
        [
            {
                "total_revenue": orders["revenue"].sum(),
                "total_orders": orders["order_id"].nunique(),
                "total_units": orders["quantity"].sum(),
                "gross_margin": orders["gross_margin"].sum(),
                "gross_margin_pct": orders["gross_margin"].sum() / orders["revenue"].sum(),
                "aov": orders["revenue"].sum() / orders["order_id"].nunique(),
                "promo_revenue_share": orders.loc[orders["is_promo_order"], "revenue"].sum() / orders["revenue"].sum(),
            }
        ]
    )

    orders.to_csv(PROCESSED_DIR / "sales_clean.csv", index=False)
    monthly.to_csv(PROCESSED_DIR / "monthly_region_category.csv", index=False)
    product_year.to_csv(PROCESSED_DIR / "product_yoy_growth.csv", index=False)
    city_growth.to_csv(PROCESSED_DIR / "city_yoy_growth.csv", index=False)
    inventory.to_csv(PROCESSED_DIR / "inventory_turnover.csv", index=False)
    promo_effectiveness.to_csv(PROCESSED_DIR / "promotion_effectiveness.csv", index=False)
    executive_summary.to_csv(PROCESSED_DIR / "executive_summary.csv", index=False)

    print(executive_summary.round(2).to_string(index=False))
    print(product_year[product_year["year"].eq(2025)].sort_values("yoy_revenue_growth").head(8).to_string(index=False))


if __name__ == "__main__":
    main()
