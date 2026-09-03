import os
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

try:
    models_page = client.models.list()
    print("Available Models:")
    for model in models_page.data:
        print(f" - {model.id}")
except Exception as e:
    print(f"Error connecting: {e}")