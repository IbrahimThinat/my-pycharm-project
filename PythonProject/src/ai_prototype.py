# ai_prototype.py

from dotenv import load_dotenv
load_dotenv()  # reads .env and loads it into environment variables

import os
import anthropic
import pandas as pd

client = anthropic.Anthropic()  # auto-detects ANTHROPIC_API_KEY from the environment

# Load your cleaned dataset from Step 2
df = pd.read_csv("../retail_store_sales_cleaned.csv")
# Take a representative sample
sample = df.sample(min(50, len(df)), random_state=42)
sample_csv = sample.to_csv(index=False)

# Hard-coded question for this prototype
question = "Which region had the most negative reviews?"

prompt = f"""You are analyzing a sample of customer review data. Here is a sample (not the full dataset):

{sample_csv}

Based on this sample, answer the following question in 2-3 plain-language sentences. 
If the sample is too small to be conclusive, say so explicitly.

Question: {question}
"""

response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=300,
    messages=[{"role": "user", "content": prompt}],
)

print(response.content[0].text)