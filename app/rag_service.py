from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import chromadb
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"
CHROMA_DIR = Path(__file__).resolve().parent.parent / "data" / "chroma"
COLLECTION_NAME = "amazon_ppc_knowledge"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def _get_embedding_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing. Please add it to your .env file.")
    return OpenAI(api_key=api_key)


def _get_embedding_model() -> str:
    return os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")


def find_knowledge_files() -> list[Path]:
    """Find all .md files under the knowledge directory."""
    if not KNOWLEDGE_DIR.exists():
        return []
    return sorted(KNOWLEDGE_DIR.rglob("*.md"))


def chunk_document(text: str, source_file: str) -> list[dict[str, Any]]:
    """Split a document into overlapping text chunks."""
    chunks = []
    paragraphs = text.split("\n\n")
    current_chunk = ""
    chunk_id = 0

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        if len(current_chunk) + len(para) + 2 > CHUNK_SIZE and current_chunk:
            chunks.append({
                "content": current_chunk.strip(),
                "source_file": source_file,
                "chunk_id": f"{Path(source_file).stem}_{chunk_id}",
            })
            chunk_id += 1
            # Keep overlap
            words = current_chunk.split()
            overlap_text = " ".join(words[-20:]) if len(words) > 20 else current_chunk
            current_chunk = overlap_text + "\n\n" + para
        else:
            current_chunk = (current_chunk + "\n\n" + para) if current_chunk else para

    if current_chunk.strip():
        chunks.append({
            "content": current_chunk.strip(),
            "source_file": source_file,
            "chunk_id": f"{Path(source_file).stem}_{chunk_id}",
        })

    return chunks


def _generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings using OpenAI API."""
    client = _get_embedding_client()
    model = _get_embedding_model()
    response = client.embeddings.create(input=texts, model=model)
    return [item.embedding for item in response.data]


def build_or_load_index() -> int:
    """Build the Chroma index if empty, otherwise reuse existing. Returns chunk count."""
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    # If collection already has data, reuse it
    if collection.count() > 0:
        return collection.count()

    # Build index from knowledge files
    knowledge_files = find_knowledge_files()
    if not knowledge_files:
        raise RuntimeError(f"No knowledge files found in {KNOWLEDGE_DIR}")

    all_chunks: list[dict[str, Any]] = []
    for filepath in knowledge_files:
        text = filepath.read_text(encoding="utf-8")
        relative_name = filepath.relative_to(KNOWLEDGE_DIR).as_posix()
        chunks = chunk_document(text, relative_name)
        all_chunks.extend(chunks)

    if not all_chunks:
        raise RuntimeError("No chunks generated from knowledge files.")

    # Generate embeddings in batches
    texts = [c["content"] for c in all_chunks]
    batch_size = 50
    all_embeddings: list[list[float]] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        all_embeddings.extend(_generate_embeddings(batch))

    # Add to Chroma
    collection.add(
        ids=[c["chunk_id"] for c in all_chunks],
        embeddings=all_embeddings,
        documents=texts,
        metadatas=[
            {"source_file": c["source_file"], "title": c["source_file"], "chunk_id": c["chunk_id"]}
            for c in all_chunks
        ],
    )

    return collection.count()


def search_knowledge(query: str, top_k: int = 3) -> list[dict[str, Any]]:
    """Search the knowledge base and return relevant chunks."""
    if not query or not query.strip():
        raise ValueError("Query must not be empty.")

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    try:
        collection = client.get_collection(name=COLLECTION_NAME)
    except Exception:
        raise RuntimeError("Knowledge base is not available. Please build the index first.")

    if collection.count() == 0:
        raise RuntimeError("Knowledge base is empty. Please build the index first.")

    query_embedding = _generate_embeddings([query])[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
    )

    output = []
    if results and results["documents"] and results["documents"][0]:
        for i, doc in enumerate(results["documents"][0]):
            metadata = results["metadatas"][0][i] if results["metadatas"] else {}
            distance = results["distances"][0][i] if results["distances"] else None
            output.append({
                "content": doc,
                "source_file": metadata.get("source_file", "unknown"),
                "chunk_id": metadata.get("chunk_id", "unknown"),
                "distance": distance,
            })

    return output
