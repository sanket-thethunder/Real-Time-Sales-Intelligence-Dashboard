from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"


def money(value: float) -> str:
    return f"Rs {value / 1_00_00_000:.1f} Cr"


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    summary = pd.read_csv(PROCESSED_DIR / "executive_summary.csv").iloc[0]
    products = pd.read_csv(PROCESSED_DIR / "product_yoy_growth.csv")
    cities = pd.read_csv(PROCESSED_DIR / "city_yoy_growth.csv")
    promo = pd.read_csv(PROCESSED_DIR / "promotion_effectiveness.csv")

    declining = products[products["year"].eq(2025)].sort_values("yoy_revenue_growth").head(3)
    growing_cities = cities[cities["year"].eq(2025)].sort_values("yoy_revenue_growth", ascending=False).head(3)
    promo_share = summary["promo_revenue_share"]

    pdf_path = REPORT_DIR / "one_page_business_recommendations.pdf"
    with PdfPages(pdf_path) as pdf:
        fig = plt.figure(figsize=(11, 8.5))
        fig.patch.set_facecolor("#ffffff")
        fig.text(0.06, 0.93, "Retail Sales Intelligence: 1-Page Business Recommendations", fontsize=18, weight="bold")
        fig.text(0.06, 0.885, "Executive view for revenue, margin, product health, city growth, inventory, and promotions.", fontsize=10)

        metrics = [
            ("GMV", money(summary["total_revenue"])),
            ("Orders", f"{int(summary['total_orders']):,}"),
            ("AOV", f"Rs {summary['aov']:,.0f}"),
            ("Margin", f"{summary['gross_margin_pct']:.1%}"),
        ]
        x = 0.06
        for label, value in metrics:
            fig.text(x, 0.80, value, fontsize=18, weight="bold", color="#0b7285")
            fig.text(x, 0.765, label, fontsize=10, color="#334e68")
            x += 0.22

        recs = [
            "1. Protect declining products: reduce replenishment and run clearance only where sell-through is weak.",
            "2. Double down on fast-growing cities: prioritize inventory allocation and localized campaigns.",
            "3. Improve promotion discipline: promos lift order volume, but monitor margin by category before scaling.",
            "4. Use monthly forecasting for Electronics and Fashion because they drive large GMV swings during festive months.",
        ]
        fig.text(0.06, 0.68, "Recommendations", fontsize=14, weight="bold")
        y = 0.63
        for rec in recs:
            fig.text(0.08, y, rec, fontsize=11)
            y -= 0.06

        fig.text(0.06, 0.38, "Watchlist: declining products in 2025", fontsize=13, weight="bold")
        y = 0.34
        for row in declining.itertuples(index=False):
            fig.text(0.08, y, f"{row.product_name} | {row.category} | YoY {row.yoy_revenue_growth:.1%}", fontsize=10)
            y -= 0.04

        fig.text(0.56, 0.38, "Expansion signals: fastest-growing cities", fontsize=13, weight="bold")
        y = 0.34
        for row in growing_cities.itertuples(index=False):
            fig.text(0.58, y, f"{row.city} | {row.region} | YoY {row.yoy_revenue_growth:.1%}", fontsize=10)
            y -= 0.04

        fig.text(0.06, 0.17, f"Promotion revenue share: {promo_share:.1%}", fontsize=12, weight="bold")
        fig.text(0.06, 0.13, "Decision rule: scale promotions only when incremental units offset gross margin dilution.", fontsize=10)
        fig.text(0.06, 0.08, "Dashboard inputs are available in data/processed for Power BI, Tableau, or Looker Studio.", fontsize=9, color="#627d98")
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

    print(f"Created {pdf_path}")


if __name__ == "__main__":
    main()
