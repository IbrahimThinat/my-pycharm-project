import os
import hashlib
from pathlib import Path
from dotenv import load_dotenv
import pandas as pd
from guardrails import validate_query_safety, sanitize_user_input

# Load environment variables securely from .env
load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Optional: Ensure the API key is present before proceeding
if not os.getenv("ANTHROPIC_API_KEY"):
    raise ValueError("Missing ANTHROPIC_APIlt_KEY in environment variables.")
def anonymize_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Anonymizes PII columns before passing data to the LLM context."""
    df_clean = df.copy()

    # Drop unnecessary PII entirely (Data Minimization)
    if 'Customer_Email' in df_clean.columns:
        df_clean = df_clean.drop(columns=['Customer_Email'])

    # Pseudonymize customer names using consistent SHA-256 hashing
    if 'Reviewer_Name' in df_clean.columns:
        df_clean['Reviewer_Name'] = df_clean['Reviewer_Name'].apply(
            lambda x: f"USER_{hashlib.sha256(str(x).encode()).hexdigest()[:8]}" if pd.notnull(x) else x
        )

    return df_clean
def find_dataset():
    possible_files = [
        PROJECT_ROOT / "retail_store_sales.csv",
        PROJECT_ROOT / "retail_store_sales_cleaned.csv",
        PROJECT_ROOT / "retail_store_sales_clean.csv",
    ]
    for file_path in possible_files:
        if file_path.exists():
            return file_path
    return None


def ask_insight_bot(user_query: str) -> dict:
    # 1. Check security guardrails before processing
    is_safe, error_msg = validate_query_safety(user_query)
    if not is_safe:
        return {
            "answer": f"⚠️ **Security Guardrail Triggered:** {error_msg}",
            "image_artifact": None
        }

    cleaned_query = sanitize_user_input(user_query)

    # 2. Dataset loading and anonymization continues below...
    csv_file = find_dataset()
    if not csv_file:
        return {
            "answer": f"**File Error**: Could not find your dataset in `{PROJECT_ROOT}`.",
            "image_artifact": None
        }

    df = pd.read_csv(csv_file)
    df = anonymize_dataset(df)
    ...
    sales_col = next(
        (c for c in df.columns if any(k in c.lower() for k in ["sales", "revenue", "amount", "price", "total"])), None)
    cat_col = next((c for c in df.columns if any(k in c.lower() for k in ["category", "type", "item"])), None)

    # Clean query text
    q = user_query.lower().strip().strip('"').strip("'")

    # 1. Top / Best-Selling Categories
    if any(k in q for k in ["top", "best", "highest"]):
        if sales_col and cat_col:
            top_cats = df.groupby(cat_col)[sales_col].sum().nlargest(3)
            answer = "### 🏆 Top 3 Best-Selling Categories\n\n"
            for idx, (cat, val) in enumerate(top_cats.items(), 1):
                answer += f"{idx}. **{cat}:** ${val:,.2f}\n"
            return {"answer": answer, "image_artifact": None}

    # 2. Average Sales per Transaction
    elif any(k in q for k in ["average", "avg", "per transaction"]):
        if sales_col:
            avg_sales = df[sales_col].mean()
            return {
                "answer": f"### 📊 Average Transaction Analysis\n\n* **Average Sales Per Transaction:** **${avg_sales:,.2f}**\n* **Total Transactions:** {len(df):,}",
                "image_artifact": None
            }

    # 3. Total Sales
    elif "total" in q and "sales" in q:
        if sales_col:
            total_sales = df[sales_col].sum()
            answer = f"### 📊 Total Sales Analysis\n\n* **Total Revenue:** **${total_sales:,.2f}**\n* **Total Transactions:** {len(df):,}\n"
            if cat_col:
                breakdown = df.groupby(cat_col)[sales_col].sum()
                answer += "\n**Sales Breakdown by Category:**\n"
                for cat, val in breakdown.items():
                    answer += f"* **{cat}:** ${val:,.2f}\n"
            return {"answer": answer, "image_artifact": None}

    # Default Overview
    total_val = df[sales_col].sum() if sales_col else 0
    answer = f"**Dataset Summary (`{csv_file.name}`):**\n* **Total Rows:** {len(df):,}\n* **Total Revenue:** ${total_val:,.2f}\n"
    return {"answer": answer, "image_artifact": None}