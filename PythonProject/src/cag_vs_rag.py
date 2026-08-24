"""
CAG vs. RAG Evaluation Script - Step 8 Optional Task
Compares latency, output quality, and structure between:
  1. RAG: Vector search (ChromaDB) -> Top-K chunks -> LLM
  2. CAG: Full document corpus injected into system prompt -> LLM
"""

import time
import os
from pathlib import Path
from groq import Groq
from rag_retriever import retrieve_context  # Your existing RAG pipeline

# Setup environment / client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
MODEL_NAME = "llama-3.3-70b-versatile"

# Load all reference docs into memory for CAG
DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"


def load_all_docs_for_cag() -> str:
    """Read all markdown/text files in docs/ into a single context string."""
    combined_docs = []
    if not DOCS_DIR.exists():
        print(f"Warning: {DOCS_DIR} not found.")
        return ""

    for file in DOCS_DIR.glob("*.md"):
        content = file.read_text(encoding="utf-8")
        combined_docs.append(f"--- DOCUMENT: {file.name} ---\n{content}\n")

    return "\n".join(combined_docs)


# 1. RAG Execution Path
def answer_with_rag(question: str):
    start_time = time.perf_counter()

    # Step A: Embed & Retrieve top chunks from ChromaDB
    retrieved_chunks = retrieve_context(question)

    # Step B: LLM Generation
    prompt = f"Context:\n{retrieved_chunks}\n\nQuestion: {question}"
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0
    )

    elapsed = time.perf_counter() - start_time
    return response.choices[0].message.content, elapsed, len(retrieved_chunks)


# 2. CAG Execution Path
def answer_with_cag(question: str, full_corpus: str):
    start_time = time.perf_counter()

    # Step A: Preload ENTIRE knowledge base directly in system prompt
    system_prompt = (
        "You are Insight Bot. Answer user questions strictly based on the provided reference corpus below.\n\n"
        f"=== REFERENCE CORPUS ===\n{full_corpus}\n========================"
    )

    # Step B: Single LLM call with preloaded context
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ],
        temperature=0.0
    )

    elapsed = time.perf_counter() - start_time
    return response.choices[0].message.content, elapsed, len(full_corpus)


def run_benchmark():
    test_questions = [
        "What are the main data quality issues identified in the retail dataset?",
        "What discount rates or promotional rules are described in the documentation?",
        "Summarize all cleaning and profiling steps applied to the dataset."
    ]

    full_corpus = load_all_docs_for_cag()
    print("=" * 80)
    print(f"CAG CORPUS LOADED: {len(full_corpus)} characters (~{len(full_corpus) // 4} tokens)")
    print("=" * 80 + "\n")

    for i, q in enumerate(test_questions, 1):
        print(f"\n--- QUESTION {i}: {q} ---")

        # Run RAG
        rag_ans, rag_time, rag_chars = answer_with_rag(q)
        print(f"\n[RAG] Time: {rag_time:.3f}s | Context Size: ~{rag_chars // 4} tokens")
        print(f"Response snippet: {rag_ans[:180]}...")

        # Run CAG
        cag_ans, cag_time, cag_chars = answer_with_cag(q, full_corpus)
        print(f"\n[CAG] Time: {cag_time:.3f}s | Context Size: ~{cag_chars // 4} tokens")
        print(f"Response snippet: {cag_ans[:180]}...")
        print("-" * 60)


if __name__ == "__main__":
    run_benchmark()