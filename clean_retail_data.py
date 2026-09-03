import hashlib
import pandas as pd

# Load raw dataset
df = pd.read_csv("retail_store_sales.csv")


# Define SHA-256 hashing function for PII
def hash_pii(val):
  if pd.isna(val):
    return val
  return hashlib.sha256(str(val).encode("utf-8")).hexdigest()[:12]


# Anonymize Customer ID column if it exists
if "Customer ID" in df.columns:
  df["Customer ID"] = df["Customer ID"].apply(hash_pii)

# Save the cleaned and anonymized file
df.to_csv("retail_store_sales_cleaned.csv", index=False)
print("Data successfully cleaned and PII anonymized!")