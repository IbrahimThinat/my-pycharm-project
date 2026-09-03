import os
import anthropic
from dotenv import load_dotenv

# Load API credentials securely from .env
load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


# Step 2 Guardrail: Input Sanitization Function
def sanitize_user_input(prompt: str) -> str:
  """Blocks prompt injection attacks and malicious code execution keywords."""
  forbidden_keywords = [
      "ignore previous instructions",
      "system prompt",
      "import os",
      "subprocess",
      "eval(",
      "exec(",
      "drop table",
  ]

  for keyword in forbidden_keywords:
    if keyword.lower() in prompt.lower():
      raise ValueError(
          f"Security Alert: Restricted command or keyword detected: '{keyword}'"
      )

  return prompt


# Example execution inside your agent loop
def run_agent_query(user_query: str):
  try:
    # 1. Enforce Input Sanitization Guardrail
    clean_prompt = sanitize_user_input(user_query)

    # 2. Proceed with Claude API call
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1000,
        messages=[{"role": "user", "content": clean_prompt}],
    )
    return response.content[0].text

  except ValueError as sec_error:
    # Handle security breach attempt cleanly
    return f"Security Violation: {sec_error}"