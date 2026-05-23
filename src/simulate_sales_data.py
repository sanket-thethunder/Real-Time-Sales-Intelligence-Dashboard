from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
RNG = np.random.default_rng(42)


CITIES = [
    "Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad",
    "Jaipur", "Lucknow", "Surat", "Indore", "Bhopal", "Nagpur", "Coimbatore", "Kochi",
    "Patna", "Chandigarh", "Noida", "Gurugram", "Vadodara", "Ludhiana", "Nashik", "Mysuru",
    "Visakhapatnam", "Vijayawada", "Thiruvananthapuram", "Madurai", "Raipur", "Ranchi",
    "Guwahati", "Bhubaneswar", "Dehradun", "Agra", "Kanpur", "Varanasi", "Meerut", "Rajkot",
    "Jodhpur", "Udaipur", "Amritsar", "Jalandhar", "Gwalior", "Aurangabad", "Salem",
    "Tiruchirappalli", "Warangal", "Mangalore", "Siliguri", "Jamshedpur",
]

REGION_MAP = {
    "North": ["Delhi", "Jaipur", "Lucknow", "Chandigarh", "Noida", "Gurugram", "Ludhiana", "Dehradun", "Agra", "Kanpur", "Varanasi", "Meerut", "Jodhpur", "Udaipur", "Amritsar", "Jalandhar", "Gwalior"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Surat", "Indore", "Bhopal", "Nagpur", "Vadodara", "Nashik", "Raipur", "Rajkot", "Aurangabad"],
    "South": ["Bengaluru", "Hyderabad", "Chennai", "Coimbatore", "Kochi", "Mysuru", "Visakhapatnam", "Vijayawada", "Thiruvananthapuram", "Madurai", "Salem", "Tiruchirappalli", "Warangal", "Mangalore"],
    "East": ["Kolkata", "Patna", "Ranchi", "Guwahati", "Bhubaneswar", "Siliguri", "Jamshedpur"],
}

CATEGORIES = {
    "Electronics": ["Smartphone", "Laptop", "Headphones", "Smartwatch", "Tablet", "Bluetooth Speaker"],
    "Fashion": ["Sneakers", "T-Shirt", "Jeans", "Backpack", "Jacket", "Kurta"],
    "Grocery": ["Rice", "Cooking Oil", "Coffee", "Snacks", "Detergent", "Breakfast Cereal"],
    "Home": ["Bedsheet", "Cookware Set", "Office Chair", "LED Lamp", "Storage Box", "Mixer Grinder"],
    "Beauty": ["Face Wash", "Shampoo", "Perfume", "Moisturizer", "Sunscreen", "Hair Oil"],
}


def city_region(city: str) -> str:
    for region, cities in REGION_MAP.items():
        if city in cities:
            return region
    return "Other"


def build_products() -> pd.DataFrame:
    rows = []
    product_id = 1
    for category, names in CATEGORIES.items():
        for name in names:
            for variant in ["Value", "Standard", "Premium"]:
                base_price = {
                    "Electronics": RNG.uniform(1800, 75000),
                    "Fashion": RNG.uniform(399, 4999),
                    "Grocery": RNG.uniform(80, 1200),
                    "Home": RNG.uniform(299, 12999),
                    "Beauty": RNG.uniform(149, 2999),
                }[category]
                margin = {
                    "Electronics": RNG.uniform(0.08, 0.18),
                    "Fashion": RNG.uniform(0.28, 0.48),
                    "Grocery": RNG.uniform(0.10, 0.22),
                    "Home": RNG.uniform(0.18, 0.36),
                    "Beauty": RNG.uniform(0.30, 0.55),
                }[category]
                rows.append(
                    {
                        "product_id": f"P{product_id:04d}",
                        "product_name": f"{variant} {name}",
                        "category": category,
                        "base_price": round(base_price, 2),
                        "gross_margin_pct": round(margin, 4),
                    }
                )
                product_id += 1
    return pd.DataFrame(rows)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    products = build_products()
    dates = pd.date_range("2023-01-01", "2025-12-31", freq="D")
    city_df = pd.DataFrame({"city": CITIES})
    city_df["region"] = city_df["city"].apply(city_region)
    city_df["market_tier"] = np.select(
        [city_df["city"].isin(CITIES[:10]), city_df["city"].isin(CITIES[10:30])],
        ["Tier 1", "Tier 2"],
        default="Tier 3",
    )

    promotions = []
    for date in dates:
        if date.month in [1, 8, 10, 11] or date.weekday() >= 5:
            if RNG.random() < 0.42:
                promotions.append(
                    {
                        "promo_id": f"PR{len(promotions) + 1:04d}",
                        "promo_date": date,
                        "category": RNG.choice(list(CATEGORIES.keys())),
                        "discount_pct": round(float(RNG.choice([0.05, 0.10, 0.15, 0.20, 0.25])), 2),
                        "promo_type": RNG.choice(["festival", "weekend", "clearance", "app_only"]),
                    }
                )
    promo_df = pd.DataFrame(promotions)

    orders = []
    inventory_rows = []
    order_id = 1
    lifecycle_decay_products = set(RNG.choice(products["product_id"], size=14, replace=False))
    breakout_products = set(RNG.choice(products.loc[~products["product_id"].isin(lifecycle_decay_products), "product_id"], size=12, replace=False))
    for date in dates:
        seasonality = 1 + (0.22 if date.month in [10, 11] else 0) + (0.10 if date.weekday() >= 5 else 0)
        yearly_growth = {2023: 1.00, 2024: 1.14, 2025: 1.27}[date.year]
        day_orders = int(RNG.poisson(155 * seasonality * yearly_growth))

        for _ in range(day_orders):
            city = RNG.choice(CITIES)
            product = products.sample(1, random_state=int(RNG.integers(0, 1_000_000))).iloc[0]
            promo_match = promo_df[(promo_df["promo_date"].eq(date)) & (promo_df["category"].eq(product["category"]))]
            discount = float(promo_match["discount_pct"].iloc[0]) if len(promo_match) else 0.0
            promo_id = promo_match["promo_id"].iloc[0] if len(promo_match) else ""

            demand_boost = 1 + discount * RNG.uniform(1.2, 2.6)
            lifecycle_multiplier = 1.0
            if product["product_id"] in lifecycle_decay_products:
                lifecycle_multiplier = {2023: 1.25, 2024: 0.92, 2025: 0.58}[date.year]
            elif product["product_id"] in breakout_products:
                lifecycle_multiplier = {2023: 0.78, 2024: 1.08, 2025: 1.45}[date.year]
            quantity = max(1, int(RNG.poisson(1.7 * demand_boost * lifecycle_multiplier)))
            unit_price = float(product["base_price"]) * (1 - discount)
            revenue = quantity * unit_price
            cost = revenue * (1 - float(product["gross_margin_pct"]))
            orders.append(
                {
                    "order_id": f"O{order_id:08d}",
                    "order_date": date,
                    "city": city,
                    "region": city_region(city),
                    "product_id": product["product_id"],
                    "product_name": product["product_name"],
                    "category": product["category"],
                    "quantity": quantity,
                    "unit_price": round(unit_price, 2),
                    "discount_pct": discount,
                    "promo_id": promo_id,
                    "revenue": round(revenue, 2),
                    "cost": round(cost, 2),
                }
            )
            order_id += 1

    orders_df = pd.DataFrame(orders)
    month_product = (
        orders_df.assign(month=orders_df["order_date"].dt.to_period("M").astype(str))
        .groupby(["month", "product_id", "product_name", "category"], as_index=False)
        .agg(units_sold=("quantity", "sum"), revenue=("revenue", "sum"))
    )
    for row in month_product.itertuples(index=False):
        opening_stock = int(row.units_sold * RNG.uniform(1.35, 2.8) + RNG.integers(20, 250))
        closing_stock = max(0, opening_stock - int(row.units_sold * RNG.uniform(0.75, 1.05)))
        inventory_rows.append(
            {
                "month": row.month,
                "product_id": row.product_id,
                "product_name": row.product_name,
                "category": row.category,
                "opening_stock_units": opening_stock,
                "closing_stock_units": closing_stock,
                "units_sold": int(row.units_sold),
            }
        )

    inventory_df = pd.DataFrame(inventory_rows)

    products.to_csv(RAW_DIR / "products.csv", index=False)
    city_df.to_csv(RAW_DIR / "cities.csv", index=False)
    promo_df.to_csv(RAW_DIR / "promotions.csv", index=False)
    orders_df.to_csv(RAW_DIR / "sales_orders.csv", index=False)
    inventory_df.to_csv(RAW_DIR / "inventory_monthly.csv", index=False)

    print(f"Generated {len(orders_df):,} sales orders")
    print(f"Generated {len(products):,} products across {len(CITIES)} cities")
    print(f"Generated {len(promo_df):,} promotions")


if __name__ == "__main__":
    main()
