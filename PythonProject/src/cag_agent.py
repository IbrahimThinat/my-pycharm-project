"""
src/cag_agent.py
---------------------------------------------------------------------
Cache-Augmented Generation (CAG) using Claude (Anthropic API).
"""

import os
from pathlib import Path
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
FINDINGS_PATH = BASE_DIR / "findings.json"
DOCS_DIR = BASE_DIR / "docs"

api_key = os.environ.get("ANTHROPIC_API_KEY") or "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"
client = Anthropic(api_key=api_key)
# Replace this line in cag_agent.py and agent_full.py:
# MODEL_NAME = "claude-3-5-sonnet-20241022"

# Use an active supported model ID:
# Replace:
# MODEL_NAME = "claude-3-5-sonnet-20240620"

# With:
# Replace:
# MODEL_NAME = "claude-3-5-sonnet-latest"

# With:
MODEL_NAME = "claude-sonnet-4-5"

def load_all_documents_for_cag() -> str:
    """Reads all reference documents into a single string for direct context injection."""
    context_blocks = []

    if FINDINGS_PATH.exists():
        context_blocks.append(f"=== FINDINGS SUMMARY ===\n{FINDINGS_PATH.read_text(encoding='utf-8')}")

    if DOCS_DIR.exists():
        for file in DOCS_DIR.glob("*.md"):
            context_blocks.append(f"=== DOCUMENTATION: {file.name} ===\n{file.read_text(encoding='utf-8')}")

    return "\n\n".join(context_blocks)


def ask_cag_bot(question: str) -> dict:
    """Executes CAG workflow with Claude."""
    print("=" * 70)
    print(f"[CAG] QUESTION: {question}")
    print("=" * 70)

    full_corpus_context = load_all_documents_for_cag()

    system_prompt = (
        "You are Insight Bot (CAG Mode), an AI data analytics assistant for retail store sales.\n"
        "You have direct access to the full reference corpus below:\n\n"
        f"{full_corpus_context}\n\n"
        "INSTRUCTIONS:\n"
        "- Answer the user's question directly using the corpus provided above."
    )

    response = client.messages.create(
        model=MODEL_NAME,
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": question}]
    )

    answer = "".join([b.text for b in response.content if b.type == "text"])
    print(f"\n[ANSWER]:\n{answer}")
    return {"answer": answer}


if __name__ == "__main__":
    ask_cag_bot("What dataset cleaning steps were completed for retail_store_sales?")