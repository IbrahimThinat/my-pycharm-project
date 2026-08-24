"""
Insight Bot — Task 25 (Challenging), part 1: vector store

A small in-memory vector store using real sentence embeddings (via the
sentence-transformers library, which runs locally — no extra API key or
billing needed). Documents are split into chunks, embedded once, and cached.
Retrieval uses cosine similarity instead of keyword overlap, so it can match
questions that are phrased differently from the source text.

Install once:
    pip install sentence-transformers numpy
"""

import os
import re
import numpy as np
from sentence_transformers import SentenceTransformer

DOCS_DIR = r"C:\Users\IbrahimAlthinat\PycharmProjects\PythonProject\docs"

_model = None
def get_model():
    global _model
    if _model is None:
        # Small, fast, good-enough model for short reference docs
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def load_documents(docs_dir: str) -> dict:
    docs = {}
    if not os.path.exists(docs_dir):
        print(f"WARNING: {docs_dir} not found. No reference documents loaded.")
        return docs
    for filename in os.listdir(docs_dir):
        if filename.endswith((".md", ".txt")):
            with open(os.path.join(docs_dir, filename), "r", encoding="utf-8") as f:
                docs[filename] = f.read()
    return docs


def chunk_text(text: str, max_chars: int = 500) -> list[str]:
    """
    Splits a document into paragraph-sized chunks (so retrieval can return
    a focused snippet instead of a whole multi-topic document). Splits on
    blank lines first, then hard-wraps anything still too long.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks = []
    for p in paragraphs:
        if len(p) <= max_chars:
            chunks.append(p)
        else:
            for i in range(0, len(p), max_chars):
                chunks.append(p[i:i + max_chars])
    return chunks


class VectorStore:
    """A minimal in-memory vector store: list of (text, source, embedding)."""

    def __init__(self):
        self.chunks: list[str] = []
        self.sources: list[str] = []
        self.embeddings: np.ndarray | None = None

    def build(self, docs: dict):
        model = get_model()
        for filename, text in docs.items():
            for chunk in chunk_text(text):
                self.chunks.append(chunk)
                self.sources.append(filename)

        if self.chunks:
            self.embeddings = model.encode(self.chunks, normalize_embeddings=True)
        print(f"Vector store built: {len(self.chunks)} chunks from {len(docs)} documents.")

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        if self.embeddings is None or len(self.chunks) == 0:
            return []

        model = get_model()
        query_vec = model.encode([query], normalize_embeddings=True)[0]

        # Cosine similarity (embeddings already normalized, so this is a dot product)
        scores = self.embeddings @ query_vec
        top_indices = np.argsort(scores)[::-1][:top_k]

        return [
            {"text": self.chunks[i], "source": self.sources[i], "score": float(scores[i])}
            for i in top_indices
        ]


# ---------------------------------------------------------------------------
# Build a module-level store once, so other files can just import and use it
# ---------------------------------------------------------------------------

_store = None
def get_vector_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
        _store.build(load_documents(DOCS_DIR))
    return _store


if __name__ == "__main__":
    store = get_vector_store()

    test_queries = [
        "What information is missing about customers?",
        "Which product is priced unusually low?",
        "Does payment type relate to what people buy?",
    ]

    for q in test_queries:
        print(f"\nQuery: {q}")
        for result in store.search(q, top_k=2):
            print(f"  [{result['score']:.3f}] ({result['source']}) {result['text'][:120]}...")