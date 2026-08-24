import pandas as pd

# 1. Load dataset
df = pd.read_csv('retail_store_sales.csv')

# Strip any accidental whitespace in column names
df.columns = df.columns.str.strip()

# 2. Fix Date Column safely
date_cols = [c for c in df.columns if 'date' in c.lower()]
if date_cols:
    df[date_cols[0]] = pd.to_datetime(df[date_cols[0]])

# Fix Category / Metadata Columns
if 'Category' in df.columns:
    df['Category'] = df['Category'].astype('category')
if 'Payment Method' in df.columns:
    df['Payment Method'] = df['Payment Method'].astype('category')
if 'Location' in df.columns:
    df['Location'] = df['Location'].astype('category')

# 3. Clean Missing Values & Duplicates
df.drop_duplicates(inplace=True)
df.dropna(inplace=True)

# 4. Save Output File
df.to_csv('retail_store_sales_cleaned.csv', index=False)

print("Dataset cleaned and saved successfully as 'retail_store_sales_cleaned.csv'!")