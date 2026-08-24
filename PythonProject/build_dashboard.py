"""
Retail Store Sales — first static dashboard
Phase 1 / Insight Bot project

Usage (in PyCharm):
    1. Make sure retail_store_sales_cleaned.csv (produced by
       clean_retail_data.py) is in the same folder as this script.
    2. Run this file. It will save a PNG dashboard image in the
       same folder and open it in a window.
"""

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

INPUT_PATH = "retail_store_sales_cleaned.csv"
OUTPUT_PATH = "retail_sales_dashboard.png"

sns.set_theme(style="whitegrid")


def load_data() -> pd.DataFrame:
    df = pd.read_csv(INPUT_PATH, parse_dates=["Transaction Date"])
    # Drop rows that couldn't be fully recovered during cleaning,
    # so the dashboard only reflects reliable records.
    df = df[~df["Incomplete Row"]]
    df["Month"] = df["Transaction Date"].dt.to_period("M").dt.to_timestamp()
    return df


def build_dashboard(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Retail store sales — Phase 1 dashboard", fontsize=16, fontweight="bold")

    # 1. Revenue over time
    monthly = df.groupby("Month")["Total Spent"].sum()
    axes[0, 0].plot(monthly.index, monthly.values, marker="o", color="#1D9E75")
    axes[0, 0].set_title("Monthly revenue")
    axes[0, 0].set_xlabel("")
    axes[0, 0].set_ylabel("Total spent ($)")
    axes[0, 0].tick_params(axis="x", rotation=45)

    # 2. Revenue by category
    by_category = df.groupby("Category")["Total Spent"].sum().sort_values(ascending=True)
    axes[0, 1].barh(by_category.index, by_category.values, color="#378ADD")
    axes[0, 1].set_title("Revenue by category")
    axes[0, 1].set_xlabel("Total spent ($)")

    # 3. Online vs in-store
    by_location = df.groupby("Location")["Total Spent"].sum()
    axes[1, 0].pie(
        by_location.values,
        labels=by_location.index,
        autopct="%1.0f%%",
        colors=["#7F77DD", "#F0997B"],
        startangle=90,
    )
    axes[1, 0].set_title("Revenue: online vs in-store")

    # 4. Payment method mix
    by_payment = df["Payment Method"].value_counts()
    axes[1, 1].bar(by_payment.index, by_payment.values, color="#D4537E")
    axes[1, 1].set_title("Transaction count by payment method")
    axes[1, 1].set_ylabel("Number of transactions")

    plt.tight_layout(rect=(0, 0, 1, 0.96))
    plt.savefig(OUTPUT_PATH, dpi=150)
    print(f"Dashboard saved to: {OUTPUT_PATH}")
    plt.show()


def main():
    df = load_data()
    build_dashboard(df)


if __name__ == "__main__":
    main()