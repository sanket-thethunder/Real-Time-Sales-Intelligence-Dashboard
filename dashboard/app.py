from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"


st.set_page_config(page_title="Retail Sales Intelligence", layout="wide")


@st.cache_data
def load_data():
    return {
        "sales": pd.read_csv(DATA_DIR / "sales_clean.csv", parse_dates=["order_date"]),
        "monthly": pd.read_csv(DATA_DIR / "monthly_region_category.csv"),
        "products": pd.read_csv(DATA_DIR / "product_yoy_growth.csv"),
        "cities": pd.read_csv(DATA_DIR / "city_yoy_growth.csv"),
        "inventory": pd.read_csv(DATA_DIR / "inventory_turnover.csv"),
        "promo": pd.read_csv(DATA_DIR / "promotion_effectiveness.csv"),
    }


def money(value: float) -> str:
    if value >= 1_00_00_000:
        return f"Rs {value / 1_00_00_000:.1f} Cr"
    if value >= 1_00_000:
        return f"Rs {value / 1_00_000:.1f} L"
    return f"Rs {value:,.0f}"


data = load_data()
sales = data["sales"]

st.title("Retail Sales Intelligence Dashboard")
st.caption("Executive sales, margin, growth, inventory, promotion, and city performance view.")

years = st.sidebar.multiselect("Year", sorted(sales["year"].unique()), default=sorted(sales["year"].unique()))
regions = st.sidebar.multiselect("Region", sorted(sales["region"].unique()), default=sorted(sales["region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(sales["category"].unique()), default=sorted(sales["category"].unique()))

view = sales[sales["year"].isin(years) & sales["region"].isin(regions) & sales["category"].isin(categories)]

revenue = view["revenue"].sum()
orders = view["order_id"].nunique()
margin = view["gross_margin"].sum()
units = view["quantity"].sum()
aov = revenue / orders
margin_pct = margin / revenue

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("GMV", money(revenue))
col2.metric("Orders", f"{orders:,}")
col3.metric("Units sold", f"{units:,}")
col4.metric("AOV", money(aov))
col5.metric("Gross margin", f"{margin_pct:.1%}")

page = st.tabs(["Executive", "Product Performance", "Regional Growth", "Forecast & Promotions", "Insights"])

with page[0]:
    monthly = (
        view.groupby("month", as_index=False)
        .agg(revenue=("revenue", "sum"), gross_margin=("gross_margin", "sum"), orders=("order_id", "nunique"))
        .sort_values("month")
    )
    left, right = st.columns(2)
    with left:
        fig = px.line(monthly, x="month", y="revenue", title="Monthly GMV trend", markers=True)
        fig.update_layout(yaxis_tickprefix="Rs ")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        region = view.groupby("region", as_index=False).agg(revenue=("revenue", "sum"), gross_margin=("gross_margin", "sum"))
        fig = px.bar(region, x="region", y="revenue", color="region", title="Revenue by region")
        fig.update_layout(showlegend=False, yaxis_tickprefix="Rs ")
        st.plotly_chart(fig, use_container_width=True)

with page[1]:
    product_2025 = data["products"][data["products"]["year"].eq(2025)].copy()
    left, right = st.columns(2)
    with left:
        top = product_2025.sort_values("revenue", ascending=False).head(15)
        fig = px.bar(top, x="revenue", y="product_name", orientation="h", color="category", title="Top products by 2025 revenue")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        bottom = product_2025.sort_values("yoy_revenue_growth").head(15)
        fig = px.bar(bottom, x="yoy_revenue_growth", y="product_name", orientation="h", color="category", title="Products losing momentum")
        fig.update_layout(xaxis_tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        product_2025.sort_values("yoy_revenue_growth").head(25)[
            ["product_id", "product_name", "category", "revenue", "units", "yoy_revenue_growth", "product_status"]
        ],
        use_container_width=True,
        hide_index=True,
    )

with page[2]:
    cities = data["cities"][data["cities"]["year"].eq(2025)].copy()
    left, right = st.columns(2)
    with left:
        fig = px.treemap(cities, path=["region", "city"], values="revenue", color="yoy_revenue_growth", color_continuous_scale="RdYlGn", title="Regional heatmap: 2025 revenue and YoY growth")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fastest = cities.sort_values("yoy_revenue_growth", ascending=False).head(15)
        fig = px.bar(fastest, x="yoy_revenue_growth", y="city", orientation="h", color="region", title="Fastest-growing cities")
        fig.update_layout(xaxis_tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

with page[3]:
    monthly_all = (
        sales.groupby("month", as_index=False)
        .agg(revenue=("revenue", "sum"))
        .sort_values("month")
    )
    monthly_all["rolling_3m_forecast"] = monthly_all["revenue"].rolling(3).mean().shift(1)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly_all["month"], y=monthly_all["revenue"], mode="lines+markers", name="Actual GMV"))
    fig.add_trace(go.Scatter(x=monthly_all["month"], y=monthly_all["rolling_3m_forecast"], mode="lines", name="3-month rolling forecast"))
    fig.update_layout(title="Forecasting trend line", yaxis_tickprefix="Rs ")
    st.plotly_chart(fig, use_container_width=True)

    promo = data["promo"].copy()
    fig = px.bar(promo, x="category", y="revenue", color="is_promo_order", barmode="group", title="Promotion vs non-promotion revenue by category")
    fig.update_layout(yaxis_tickprefix="Rs ")
    st.plotly_chart(fig, use_container_width=True)

with page[4]:
    st.subheader("Business recommendations")
    st.write(
        """
        1. Protect declining products by reducing replenishment and using targeted clearance where sell-through is weak.
        2. Allocate inventory and campaigns toward the fastest-growing cities in 2025 instead of spreading budget evenly.
        3. Keep promotions category-specific: scale them only where incremental units compensate for margin dilution.
        4. Use the 3-month rolling trend as a simple planning baseline before festive and weekend promotion windows.
        """
    )
    inv = data["inventory"].sort_values("inventory_turnover_rate", ascending=False).head(20)
    st.dataframe(
        inv[["month", "product_id", "product_name", "category", "units_sold", "inventory_turnover_rate", "sell_through_rate"]],
        use_container_width=True,
        hide_index=True,
    )
