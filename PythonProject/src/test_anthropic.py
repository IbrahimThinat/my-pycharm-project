import os
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("ANTHROPIC_API_KEY") or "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"
client = Anthropic(api_key=api_key)

print("Checking available models for your API Key...")
try:
    models_page = client.models.list()
    for model in models_page.data:
        print(f" -> Available Model: {model.id}")
except Exception as e:
    print(f"Failed to fetch models list: {e}")