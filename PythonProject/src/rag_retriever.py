import os
from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions

# Initialize local persistent vector database
CHROMA_PATH = "./chroma_db"
client = chromadb.PersistentClient(path=CHROMA_PATH)

# Use a lightweight sentence transformer for embedding text
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

collection = client.get_or_create_collection(
    name="insight_bot_docs",
    embedding_function=embedding_fn
)

def index_docs(docs_folder: str = "docs"):
    """Reads all markdown files in the docs folder and indexes them into ChromaDB."""
    docs_path = Path(docs_folder)
    if not docs_path.exists():
        print(f"Directory '{docs_folder}' not found.")
        return

    documents, ids, metadatas = [], [], []
    doc_id = 0

    for file in docs_path.glob("*.md"):
        with open(file, "r", encoding="utf-8") as f:
            content = f.read()

        # Simple section chunking by double newlines
        chunks = [chunk.strip() for chunk in content.split("\n\n") if chunk.strip()]
        for idx, chunk in enumerate(chunks):
            documents.append(chunk)
            ids.append(f"{file.stem}_{idx}")
            metadatas.append({"source": file.name})

    if documents:
        collection.upsert(documents=documents, ids=ids, metadatas=metadatas)
        print(f"Successfully indexed {len(documents)} document chunks into ChromaDB.")

def retrieve_context(query: str, n_results: int = 2) -> str:
    """Queries ChromaDB and returns top matching document chunks as context."""
    results = collection.query(query_texts=[query], n_results=n_results)
    retrieved_chunks = results.get("documents", [[]])[0]
    return "\n\n---\n\n".join(retrieved_chunks)

if __name__ == "__main__":
    # Index documents on script run
    index_docs()