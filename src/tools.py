import os
import pandas as pd

# Get the absolute path to the project root (one directory up from src/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "retail_store_sales_cleaned.csv")

# Load the cleaned dataset dynamically regardless of working directory
df = pd.read_csv(CSV_PATH)


def calculate_aggregate(column_name: str, agg_type: str = "sum") -> str:
  """Calculates aggregate metrics (sum, mean, count) on numeric columns in the dataset."""
  if column_name not in df.columns:
    return f"Column '{column_name}' not found in dataset."

  if agg_type == "sum":
    total = df[column_name].sum()
    return f"The total sum of {column_name} is {total:,.2f}"
  elif agg_type == "mean":
    avg = df[column_name].mean()
    return f"The average of {column_name} is {avg:,.2f}"

  return "Unsupported aggregation type."