import pandas as pd

df = pd.read_csv("data/retail_store_sales_cleaned.csv")
print(df.head(20))
print(df.shape)