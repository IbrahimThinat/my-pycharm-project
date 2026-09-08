import os
import json
import anthropic
from dotenv import load_dotenv

from prompts import SYSTEM_PROMPT
from rag_retriever import index_docs, retrieve_context

# Load API credentials from .env
load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")

if not api_key:
    raise ValueError("ANTHROPIC_API_KEY was not found in .env")

client = anthropic.Anthropic(api_key=api_key)

BASE_DIR = r"C:\Users\IbrahimAlthinat\PycharmProjects\PythonProject"
FINDINGS_PATH = os.path.join(BASE_DIR, "outputs", "findings.json")
DOCS_DIR = os.path.join(BASE_DIR, "docs")

# Index reference docs once when this module loads, so retrieve_context()
# has something to search.
index_docs(DOCS_DIR)


def load_findings() -> dict:
    if not os.path.exists(FINDINGS_PATH):
        print(f"WARNING: {FINDINGS_PATH} not found. Using empty findings context.")
        return {"findings": [], "qa_test_cases": []}
    with open(FINDINGS_PATH, "r") as f:
        return json.load(f)


# ============================================================
# SECURITY GUARDRAIL (unchanged — kept as-is)
# ============================================================

def sanitize_user_input(prompt: str) -> str:
    """Blocks prompt injection and dangerous code keywords."""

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


# ============================================================
# AGENT — now grounded in findings.json + RAG, not a bare call
# ============================================================

def run_agent_query(user_query: str):

    try:
        # Security check
        clean_prompt = sanitize_user_input(user_query)

        # Build grounded context: structured findings + retrieved doc excerpts
        findings_context = load_findings()
        doc_context = retrieve_context(clean_prompt)

        full_prompt = f"""Structured findings already computed (Step 5 EDA):
{json.dumps(findings_context, indent=2)}

Reference document excerpts retrieved for this question:
{doc_context if doc_context else "(no matching reference documents found)"}

Question: {clean_prompt}
"""

        # Claude API — now with the system prompt actually attached
        response = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": full_prompt
                }
            ],
        )

        answer = response.content[0].text

        return {
            "answer": answer,
            "image_artifact": None
        }

    except ValueError as sec_error:

        return {
            "answer": f"Security Violation: {sec_error}",
            "image_artifact": None
        }

    except Exception as e:

        return {
            "answer": f"An error occurred: {e}",
            "image_artifact": None
        }


# ============================================================
# FUNCTION USED BY STREAMLIT
# ============================================================

def ask_insight_bot(user_query: str):
    return run_agent_query(user_query)