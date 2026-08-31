# Insight Bot 🤖📊

An interactive analytical tool that processes sales data, generates automated visualizations, and provides LLM-driven query responses with built-in PII anonymization and security guardrails.

## Features
- **Data Anonymization:** Drops sensitive PII and pseudonymizes user identifiers via SHA-256 hashing.
- **Input Guardrails:** Intercepts prompt injection attacks and validates input length before calling LLM APIs.
- **Interactive Dashboard:** Built using Streamlit for seamless sales dataset exploration.

## Setup & Running Locally

1. **Environment Setup:**
   Create a `.env` file in the root directory and add your key:
   ```env
   ANTHROPIC_API_KEY=your_api_key_here