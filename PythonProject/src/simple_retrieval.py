"""
Insight Bot — Task 24 (Simple)

Simple keyword-based retrieval over a handful of short reference documents
(data profile, findings write-up, FAQ). Before answering a question, the bot
searches these docs for keyword overlap and includes the most relevant
snippet(s) in its context — no embeddings, no vector database, just plain
word-matching. This is the "before you build the real thing, prove the shape
works" version — Task 25 replaces the matching logic with real embeddings.

Docs live in ../docs/ relative to this file's expected location (src/).
Adjust DOCS_DIR below if your project places them elsewhere.
"""

import os
import re
import json
from collections import Counter
from dotenv import load_dotenv
load_dotenv()

import anthropic
from prompts import SYSTEM_PROMPT

client = anthropic.Anthropic()

# Use an absolute path if you hit the same relative-path issues as earlier steps
DOCS_DIR = r"C:\Users\IbrahimAlthinat\PycharmProjects\PythonProject\docs"


# ---------------------------------------------------------------------------
# 1. Load all reference documents into memory
# ---------------------------------------------------------------------------

def load_documents(docs_dir: str) -> dict:
    """Returns {filename: full_text} for every .md/.txt file in docs_dir."""
    docs = {}
    if not os.path.exists(docs_dir):
        print(f"WARNING: {docs_dir} not found. No reference documents loaded.")
        return docs

    for filename in os.listdir(docs_dir):
        if filename.endswith((".md", ".txt")):
            path = os.path.join(docs_dir, filename)
            with open(path, "r", encoding="utf-8") as f:
                docs[filename] = f.read()
    return docs


# ---------------------------------------------------------------------------
# 2. Simple keyword search — no embeddings, just word overlap scoring
# ---------------------------------------------------------------------------

STOPWORDS = {"the", "a", "an", "is", "are", "was", "were", "what", "which",
             "who", "how", "does", "do", "did", "of", "in", "on", "to", "and",
             "or", "for", "this", "that", "with", "can", "could", "would"}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-zA-Z']+", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 2]


def keyword_search(question: str, docs: dict, top_k: int = 2) -> list[dict]:
    """
    Scores each document by how many question keywords it contains
    (simple term-frequency overlap), returns the top_k highest-scoring docs.
    """
    query_terms = set(tokenize(question))
    if not query_terms:
        return []

    scored = []
    for filename, text in docs.items():
        doc_terms = tokenize(text)
        doc_counts = Counter(doc_terms)
        score = sum(doc_counts[term] for term in query_terms)
        if score > 0:
            scored.append({"filename": filename, "score": score, "text": text})

    scored.sort(key=lambda d: d["score"], reverse=True)
    return scored[:top_k]


# ---------------------------------------------------------------------------
# 3. Ask the bot, injecting retrieved doc snippets into context
# ---------------------------------------------------------------------------

def ask_with_retrieval(question: str, docs: dict) -> str:
    retrieved = keyword_search(question, docs, top_k=2)

    if retrieved:
        context_block = "\n\n".join(
            f"--- From {r['filename']} ---\n{r['text']}" for r in retrieved
        )
        print(f"[retrieved] {[r['filename'] for r in retrieved]}")
    else:
        context_block = "(no matching reference documents found)"
        print("[retrieved] none")

    prompt = f"""Reference documents retrieved for this question:

{context_block}

Question: {question}
"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(block.text for block in response.content if block.type == "text")


if __name__ == "__main__":
    documents = load_documents(DOCS_DIR)
    print(f"Loaded {len(documents)} reference documents: {list(documents.keys())}\n")

    test_questions = [
        "What columns are in this dataset, and are there any known data quality issues?",
        "What can Insight Bot NOT answer questions about?",
        "Summarize the key EDA findings about pricing.",
        "Is this dataset connected to a live business system?",
    ]

    for q in test_questions:
        print(f"{'=' * 60}\nQ: {q}\n{'=' * 60}")
        print(ask_with_retrieval(q, documents))
        print()