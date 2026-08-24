import pandas as pd


def run_insight_bot():
    # 1. Load the cleaned dataset
    try:
        df = pd.read_csv('retail_store_sales_cleaned.csv')
    except FileNotFoundError:
        print("Error: Could not find 'retail_store_sales_cleaned.csv'. Run my_cleaner.py first!")
        return

    print("==========================================")
    print("🤖 INSIGHT BOT REPORT")
    print("==========================================")
    print(f" Total Rows Analyzed: {len(df)}")
    print("------------------------------------------")

    # 2. Revenue & Sales Insights
    numeric_cols = df.select_dtypes(include=['number']).columns
    sales_col = [c for c in numeric_cols if 'total' in c.lower() or 'amount' in c.lower() or 'price' in c.lower()]

    if sales_col:
        col = sales_col[0]
        total_revenue = df[col].sum()
        avg_revenue = df[col].mean()
        print(f" Total Sales ({col}): ${total_revenue:,.2f}")
        print(f" Average Transaction Value: ${avg_revenue:,.2f}")

    # 3. Category Insights
    if 'Category' in df.columns:
        top_cat = df['Category'].value_counts().idxmax()
        top_cat_count = df['Category'].value_counts().max()
        print(f" Top Category: {top_cat} ({top_cat_count} sales)")

    # 4. Payment Method Insights
    if 'Payment Method' in df.columns:
        top_pay = df['Payment Method'].value_counts().idxmax()
        print(f" Most Popular Payment Method: {top_pay}")

    # 5. Location Insights
    if 'Location' in df.columns:
        top_loc = df['Location'].value_counts().idxmax()
        print(f" Highest Volume Location: {top_loc}")

    print("==========================================")
    print(" Insight Bot analysis complete!")


if __name__ == "__main__":
    run_insight_bot()