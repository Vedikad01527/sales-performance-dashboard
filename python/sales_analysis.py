"""Sales Performance Dashboard — cleaning, analysis, summaries and charts.

Run from the project root:
    python3 python/sales_analysis.py

Reads  data/raw_sales_data.csv      (synthetic sample data with some messiness)
Writes data/cleaned_sales_data.csv
       reports/monthly_summary.csv, region_summary.csv,
               category_summary.csv, top_products.csv
       dashboard/sales_dashboard.png
and prints a KPI summary.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw_sales_data.csv"
CLEANED = ROOT / "data" / "cleaned_sales_data.csv"
REPORTS = ROOT / "reports"
DASHBOARD_PNG = ROOT / "dashboard" / "sales_dashboard.png"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.titlesize": 12,
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
    }
)
NAVY = "#1F3864"
TEAL = "#2E75B6"
ORANGE = "#ED7D31"
GREY = "#595959"


def inr_lakh(x, _pos=None):
    return f"₹{x / 1e5:.0f}L"


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    print(f"Raw rows: {len(df)}")

    # 1) Remove exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    print(f"Duplicates removed: {before - len(df)}")

    # 2) Standardise text casing / stray spaces
    for col in ["Region", "Category", "City", "Customer_Segment", "Sales_Channel", "Product"]:
        df[col] = df[col].astype("string").str.strip().str.title()
    # Fix title-casing side effects
    df["Category"] = df["Category"].replace({"Home & Kitchen": "Home & Kitchen",
                                             "Sports & Fitness": "Sports & Fitness"})

    # 3) Parse mixed-format dates
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], format="mixed", dayfirst=True, errors="coerce")
    bad_dates = int(df["Order_Date"].isna().sum())
    df = df.dropna(subset=["Order_Date"])
    print(f"Rows dropped for unparseable dates: {bad_dates}")

    # 4) Numeric types + missing values
    for col in ["Quantity", "Unit_Price_INR", "Discount", "Sales_Amount_INR", "Profit_INR"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    # Missing discount: derive it from Sales_Amount = Qty * Unit Price * (1 - Discount)
    missing_discount = int(df["Discount"].isna().sum())
    implied = 1 - df["Sales_Amount_INR"] / (df["Quantity"] * df["Unit_Price_INR"])
    df["Discount"] = df["Discount"].fillna(implied.round(2)).clip(lower=0, upper=0.9)
    print(f"Missing discount values derived from sales amount: {missing_discount}")
    # Missing profit: estimate from category median margin (documented assumption)
    df["Profit_Margin"] = df["Profit_INR"] / df["Sales_Amount_INR"]
    cat_margin = df.groupby("Category")["Profit_Margin"].transform("median")
    missing_profit = int(df["Profit_INR"].isna().sum())
    df.loc[df["Profit_INR"].isna(), "Profit_INR"] = (
        df.loc[df["Profit_INR"].isna(), "Sales_Amount_INR"] * cat_margin[df["Profit_INR"].isna()]
    ).round(2)
    print(f"Missing profit values estimated from category median margin: {missing_profit}")
    # Missing city: label Unknown rather than dropping the order
    df["City"] = df["City"].fillna("Unknown")

    # 5) Revenue check: Sales_Amount should equal Qty * Unit Price * (1 - Discount)
    expected = (df["Quantity"] * df["Unit_Price_INR"] * (1 - df["Discount"])).round(2)
    mismatch = int((np.abs(expected - df["Sales_Amount_INR"]) > 1.0).sum())
    print(f"Revenue check mismatches (> ₹1): {mismatch}")

    # 6) Derived columns
    df["Order_Date"] = df["Order_Date"].dt.normalize()
    df["Year"] = df["Order_Date"].dt.year
    df["Month"] = df["Order_Date"].dt.to_period("M").astype(str)
    df["Month_Name"] = df["Order_Date"].dt.strftime("%b %Y")
    df["Profit_Margin"] = (df["Profit_INR"] / df["Sales_Amount_INR"]).round(4)

    df = df.sort_values("Order_Date").reset_index(drop=True)
    print(f"Cleaned rows: {len(df)}")
    return df


def summarise(df: pd.DataFrame):
    monthly = (
        df.groupby(["Month", "Month_Name"], as_index=False)
        .agg(Orders=("Order_ID", "count"), Revenue_INR=("Sales_Amount_INR", "sum"),
             Profit_INR=("Profit_INR", "sum"), Quantity=("Quantity", "sum"))
        .sort_values("Month")
    )
    monthly["Profit_Margin_Pct"] = (monthly["Profit_INR"] / monthly["Revenue_INR"] * 100).round(2)
    monthly["Revenue_MoM_Pct"] = (monthly["Revenue_INR"].pct_change() * 100).round(2)

    def grouped(col):
        g = (
            df.groupby(col, as_index=False)
            .agg(Orders=("Order_ID", "count"), Revenue_INR=("Sales_Amount_INR", "sum"),
                 Profit_INR=("Profit_INR", "sum"))
            .sort_values("Revenue_INR", ascending=False)
        )
        g["Revenue_Share_Pct"] = (g["Revenue_INR"] / g["Revenue_INR"].sum() * 100).round(2)
        g["Profit_Margin_Pct"] = (g["Profit_INR"] / g["Revenue_INR"] * 100).round(2)
        return g

    region = grouped("Region")
    category = grouped("Category")

    top_products = (
        df.groupby(["Product", "Category"], as_index=False)
        .agg(Orders=("Order_ID", "count"), Quantity=("Quantity", "sum"),
             Revenue_INR=("Sales_Amount_INR", "sum"), Profit_INR=("Profit_INR", "sum"))
        .sort_values("Revenue_INR", ascending=False)
        .head(10)
    )
    top_products["Profit_Margin_Pct"] = (
        top_products["Profit_INR"] / top_products["Revenue_INR"] * 100
    ).round(2)
    return monthly, region, category, top_products


def make_dashboard(df, monthly, region, category):
    total_revenue = df["Sales_Amount_INR"].sum()
    total_profit = df["Profit_INR"].sum()
    orders = len(df)
    aov = total_revenue / orders
    margin = total_profit / total_revenue * 100

    fig = plt.figure(figsize=(14, 8))
    fig.patch.set_facecolor("white")
    gs = fig.add_gridspec(3, 3, height_ratios=[0.55, 1.4, 1.4], hspace=0.55, wspace=0.35)

    fig.suptitle("Sales Performance Dashboard — 2025 (Synthetic Sample Data)",
                 fontsize=16, fontweight="bold", color=NAVY, y=0.98)

    # KPI cards
    kpis = [
        ("Total Revenue", f"₹{total_revenue / 1e7:.2f} Cr"),
        ("Total Profit", f"₹{total_profit / 1e7:.2f} Cr"),
        ("Total Orders", f"{orders:,}"),
        ("Avg Order Value", f"₹{aov:,.0f}"),
        ("Profit Margin", f"{margin:.1f}%"),
    ]
    ax = fig.add_subplot(gs[0, :])
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    for i, (label, value) in enumerate(kpis):
        x = 0.02 + i * 0.196
        ax.text(x + 0.085, 0.72, value, ha="center", va="center", fontsize=15,
                fontweight="bold", color=NAVY,
                bbox=dict(boxstyle="round,pad=0.55", facecolor="#DDEBF7", edgecolor=TEAL))
        ax.text(x + 0.085, 0.12, label, ha="center", va="center", fontsize=9.5, color=GREY)

    # Monthly revenue trend
    ax1 = fig.add_subplot(gs[1, :2])
    ax1.plot(monthly["Month_Name"], monthly["Revenue_INR"], marker="o", color=TEAL, linewidth=2.5)
    ax1.fill_between(monthly["Month_Name"], monthly["Revenue_INR"], alpha=0.15, color=TEAL)
    ax1.set_title("Monthly Revenue Trend", fontweight="bold", color=NAVY)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(inr_lakh))
    ax1.tick_params(axis="x", rotation=35)
    ax1.grid(axis="y", alpha=0.3)

    # Category revenue
    ax2 = fig.add_subplot(gs[1, 2])
    cat = category.sort_values("Revenue_INR")
    ax2.barh(cat["Category"], cat["Revenue_INR"], color=ORANGE)
    ax2.set_title("Revenue by Category", fontweight="bold", color=NAVY)
    ax2.xaxis.set_major_formatter(mticker.FuncFormatter(inr_lakh))
    ax2.grid(axis="x", alpha=0.3)

    # Region revenue
    ax3 = fig.add_subplot(gs[2, :2])
    reg = region.sort_values("Revenue_INR", ascending=False)
    ax3.bar(reg["Region"], reg["Revenue_INR"], color=TEAL)
    ax3.set_title("Revenue by Region", fontweight="bold", color=NAVY)
    ax3.yaxis.set_major_formatter(mticker.FuncFormatter(inr_lakh))
    ax3.set_ylim(0, reg["Revenue_INR"].max() * 1.15)
    ax3.grid(axis="y", alpha=0.3)
    for _, r in reg.iterrows():
        ax3.text(r["Region"], r["Revenue_INR"], f"{r['Revenue_Share_Pct']:.1f}%",
                 ha="center", va="bottom", fontsize=9, color=GREY)

    # Monthly profit margin
    ax4 = fig.add_subplot(gs[2, 2])
    ax4.bar(monthly["Month_Name"], monthly["Profit_Margin_Pct"], color="#70AD47")
    ax4.set_title("Monthly Profit Margin %", fontweight="bold", color=NAVY)
    ax4.tick_params(axis="x", rotation=35)
    ax4.grid(axis="y", alpha=0.3)

    DASHBOARD_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(DASHBOARD_PNG, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Dashboard image saved: {DASHBOARD_PNG}")


def main():
    raw = pd.read_csv(RAW)
    df = clean_data(raw)

    CLEANED.parent.mkdir(parents=True, exist_ok=True)
    out = df.copy()
    out["Order_Date"] = out["Order_Date"].dt.strftime("%Y-%m-%d")
    out.to_csv(CLEANED, index=False)
    print(f"Cleaned data saved: {CLEANED} ({len(out)} rows)")

    monthly, region, category, top_products = summarise(df)
    REPORTS.mkdir(parents=True, exist_ok=True)
    monthly.to_csv(REPORTS / "monthly_summary.csv", index=False)
    region.to_csv(REPORTS / "region_summary.csv", index=False)
    category.to_csv(REPORTS / "category_summary.csv", index=False)
    top_products.to_csv(REPORTS / "top_products.csv", index=False)
    print(f"Summary CSVs saved in {REPORTS}")

    make_dashboard(df, monthly, region, category)

    total_revenue = df["Sales_Amount_INR"].sum()
    total_profit = df["Profit_INR"].sum()
    print("\n===== KPI SUMMARY =====")
    print(f"Total orders        : {len(df):,}")
    print(f"Total revenue       : ₹{total_revenue:,.2f}  (₹{total_revenue / 1e7:.2f} Cr)")
    print(f"Total profit        : ₹{total_profit:,.2f}  (₹{total_profit / 1e7:.2f} Cr)")
    print(f"Average order value : ₹{total_revenue / len(df):,.2f}")
    print(f"Profit margin       : {total_profit / total_revenue * 100:.2f}%")
    print(f"Date range          : {df['Order_Date'].min().date()} to {df['Order_Date'].max().date()}")
    print(f"Unique customers    : {df['Customer_ID'].nunique():,}")
    best_month = monthly.loc[monthly["Revenue_INR"].idxmax()]
    print(f"Best month          : {best_month['Month_Name']} (₹{best_month['Revenue_INR']:,.0f})")
    print(f"Top region          : {region.iloc[0]['Region']} ({region.iloc[0]['Revenue_Share_Pct']:.1f}% of revenue)")
    print(f"Top category        : {category.iloc[0]['Category']} ({category.iloc[0]['Revenue_Share_Pct']:.1f}% of revenue)")
    print(f"Top product         : {top_products.iloc[0]['Product']} (₹{top_products.iloc[0]['Revenue_INR']:,.0f})")
    print("\nMonthly summary:\n", monthly.to_string(index=False))
    print("\nRegion summary:\n", region.to_string(index=False))
    print("\nCategory summary:\n", category.to_string(index=False))
    print("\nTop products:\n", top_products.to_string(index=False))


if __name__ == "__main__":
    main()
