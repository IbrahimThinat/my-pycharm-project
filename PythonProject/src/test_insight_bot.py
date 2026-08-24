"""
Insight Bot — Test Harness (Steps 6 + 8 combined)

Loads outputs/findings.json (Step 5) AND retrieves relevant reference-doc
chunks via rag_retriever.py (Step 8), then combines BOTH into the context
sent to the model. This is the fix for the earlier version, which dropped
findings.json entirely when RAG was added.

Uses Groq (OpenAI-compatible). Model is openai/gpt-oss-120b — NOT
llama-3.3-70b-versatile, which is deprecated on Groq and returns a 404.

A short delay is added between questions to stay under Groq's free-tier
rate limit.
"""

import json
import os
import time
from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

from prompts import SYSTEM_PROMPT, FULL_SYSTEM_PROMPT
from rag_retriever import index_docs, retrieve_context

MODEL_NAME = "openai/gpt-oss-120b"  # confirmed working — do not revert to llama-3.3-70b-versatile

FINDINGS_PATH = r"C:\Users\IbrahimAlthinat\PycharmProjects\PythonProject\outputs\findings.json"

DELAY_BETWEEN_CALLS = 3  # seconds — keeps us under Groq's free-tier rate limit


def load_context():
    if not os.path.exists(FINDINGS_PATH):
        print(f"WARNING: {FINDINGS_PATH} not found. Using empty findings context.")
        return {"findings": [], "qa_test_cases": []}
    with open(FINDINGS_PATH, "r") as f:
        return json.load(f)


def call_llm(system_prompt: str, question: str, findings_context: dict, use_rag: bool = True) -> str:
    """
    Builds a single prompt combining BOTH sources of grounding:
      1. Structured findings from Step 5 (outliers, t-test, chi-square, etc.)
      2. Unstructured reference doc chunks retrieved via RAG (Step 8), if use_rag=True

    Both go into context together — neither replaces the other.
    """
    doc_context = retrieve_context(question) if use_rag else ""

    prompt = f"""Structured findings from EDA (Step 5):

{json.dumps(findings_context, indent=2)}

Reference document excerpts retrieved for this question:

{doc_context if doc_context else "(no matching reference documents found)"}

Question: {question}
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        max_tokens=600,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content


def run_task_19(context):
    test_questions = [
        "Is Item_6_FOOD priced differently than other items?",
        "Is there a relationship between Category and Payment Method?",
        "What's the average Total Spent?",
        "Are there any outliers in Price Per Unit?",
        "What's the busiest store location?",  # deliberately NOT in the data
    ]

    print("=" * 60)
    print("TASK 19 — Base system prompt (findings + RAG combined)")
    print("=" * 60)

    for q in test_questions:
        answer = call_llm(SYSTEM_PROMPT, q, context)
        print(f"\nQ: {q}\nA: {answer}\n{'-' * 40}")
        time.sleep(DELAY_BETWEEN_CALLS)


def run_task_20(context):
    test_questions = [
        "Is Item_6_FOOD priced differently than other items?",
        "Is there a relationship between Category and Payment Method?",
        "Are there any outliers in Price Per Unit?",
        "What's the busiest store location?",
    ]

    print("\n" + "=" * 60)
    print("TASK 20 — Structured JSON output (findings + RAG combined)")
    print("=" * 60)

    results = []
    for q in test_questions:
        raw = call_llm(FULL_SYSTEM_PROMPT, q, context)
        try:
            parsed = json.loads(raw)
            status = "OK"
        except json.JSONDecodeError:
            parsed = {"answer": raw, "confidence": "low", "chart_spec": {"type": "none"}, "source_finding": None}
            status = "FAILED TO PARSE"

        print(f"\nQ: {q}")
        print(f"Parse status: {status}")
        print(json.dumps(parsed, indent=2))
        results.append({"question": q, "status": status, "parsed": parsed})
        time.sleep(DELAY_BETWEEN_CALLS)

    failed = [r for r in results if r["status"] != "OK"]
    print(f"\n{len(results) - len(failed)}/{len(results)} responses parsed cleanly.")
    return results


if __name__ == "__main__":
    ctx = load_context()

    print("Indexing reference documents for RAG...")
    index_docs()
    print()

    run_task_19(ctx)
    run_task_20(ctx)