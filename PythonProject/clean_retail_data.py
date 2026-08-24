"""
Retail Store Sales — profiling & cleaning script
Phase 1/2 / Insight Bot project

Usage (in PyCharm):
    1. Put retail_store_sales.csv in the same folder as this script
       (or update INPUT_PATH below).
    2. Run this file. It will print a profile report to the console
       and write a cleaned CSV next to the original. That output file
       is the exact dataset Insight Bot will query later.
"""

import numpy as np
import pandas as pd

INPUT_PATH = "retail_store_sales.csv"
OUTPUT_PATH = "retail_store_sales_cleaned.csv"


def profile(df: pd.DataFrame) -> None:
    """Print row/column counts, types, and null summary."""
    print("=" * 60)
    print("DATA PROFILE")
    print("=" * 60)
    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}\n")

    print("Column types:")
    print(df.dtypes, "\n")

    nulls = df.isnull().sum()
    null_pct = (nulls / len(df) * 100).round(2)
    summary = pd.DataFrame({"nulls": nulls, "null_pct": null_pct})
    print("Missing values:")
    print(summary[summary["nulls"] > 0], "\n")

    print(f"Duplicate rows: {df.duplicated().sum()}")
    print(f"Unique Transaction IDs: {df['Transaction ID'].nunique()} / {len(df)}")
    print(f"Unique customers: {df['Customer ID'].nunique()}")
    print(f"Unique items: {df['Item'].nunique()}")
    print(f"Date range: {df['Transaction Date'].min()} to {df['Transaction Date'].max()}")
    print("=" * 60, "\n")


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Apply cleaning rules based on the data profile findings."""
    df = df.copy()

    # 1. Parse dates properly
    df["Transaction Date"] = pd.to_datetime(df["Transaction Date"], errors="coerce")

    # 2. Total Spent = Price Per Unit * Quantity mathematical recovery
    has_price = df["Price Per Unit"].notna()
    has_qty = df["Quantity"].notna()
    has_total = df["Total Spent"].notna()

    # Recover Total Spent
    mask = has_price & has_qty & ~has_total
    df.loc[mask, "Total Spent"] = df.loc[mask, "Price Per Unit"] * df.loc[mask, "Quantity"]

    # Recover Quantity
    mask = has_price & ~has_qty & has_total
    df.loc[mask, "Quantity"] = df.loc[mask, "Total Spent"] / df.loc[mask, "Price Per Unit"]

    # Recover Price Per Unit
    mask = ~has_price & has_qty & has_total
    df.loc[mask, "Price Per Unit"] = df.loc[mask, "Total Spent"] / df.loc[mask, "Quantity"]

    # 3. Numeric Columns: Fill any remaining missing numeric values with the column mean
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        if df[col].isnull().any():
            mean_val = df[col].mean()
            df[col] = df[col].fillna(mean_val)

    # 4. String / Categorical Columns: Keep missing values as np.nan (do NOT fill with "Unknown")
    string_cols = df.select_dtypes(include=["object", "category"]).columns
    for col in string_cols:
        # Replaces any literal "Unknown" strings with np.nan to maintain consistency
        df[col] = df[col].replace("Unknown", np.nan)

    # Ensure 'Discount Applied' missing values remain np.nan
    if "Discount Applied" in df.columns:
        df["Discount Applied"] = df["Discount Applied"].where(df["Discount Applied"].notna(), np.nan)

    # 5. Flag rows that still have missing values in non-numeric/string columns
    still_missing = df.isnull().any(axis=1)
    df["Incomplete Row"] = still_missing

    # 6. Remove exact duplicate rows (keeps the first occurrence)
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    if removed:
        print(f"Removed {removed} duplicate row(s).")

    # 7. Enforce final dtypes for downstream tools
    cat_cols = ["Category", "Payment Method", "Location", "Discount Applied"]
    for col in cat_cols:
        if col in df.columns:
            df[col] = df[col].astype("category")

    if "Quantity" in df.columns:
        df["Quantity"] = df["Quantity"].round().astype("Int64")  # nullable integer

    return df


def main():
    df = pd.read_csv(INPUT_PATH)
    profile(df)

    cleaned = clean(df)

    n_incomplete = cleaned["Incomplete Row"].sum()
    print(f"Rows with remaining missing values (strings/dates): {n_incomplete} / {len(cleaned)}")

    cleaned.to_csv(OUTPUT_PATH, index=False)
    print(f"\nCleaned dataset written to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()