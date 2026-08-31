"""
embedder.py — The heart of RAG

What this file does:
1. Takes chunks of text (from pdf_loader or excel_loader)
2. Converts each chunk into an "embedding" (a list of 384 numbers)
3. Stores the embedding + original text + metadata in ChromaDB

WHAT IS AN EMBEDDING?
Think of it like GPS coordinates for meaning.
"What is photosynthesis?" → [0.12, -0.45, 0.78, ... 384 numbers]
"How do plants make food?" → [0.11, -0.43, 0.80, ... 384 numbers]  ← very close!
"What is the capital of France?" → [-0.92, 0.33, -0.21, ...]        ← far away

ChromaDB stores all these coordinates. When you ask a question,
it finds the text chunks with the CLOSEST coordinates = most relevant chunks.
"""

import sys
from pathlib import Path
from typing import List, Dict

import chromadb
from sentence_transformers import SentenceTransformer

# Add parent to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from config import (
    EMBEDDING_MODEL,
    ACADEMIC_CHROMA_DIR,
    SCHOOL_CHROMA_DIR,
    ACADEMIC_COLLECTION,
    SCHOOL_COLLECTION,
)

# ─── Load the embedding model (downloads once, ~90MB) ────────────────────────
print("⏳ Loading embedding model... (first run downloads ~90MB, please wait)")
_model = SentenceTransformer(EMBEDDING_MODEL)
print("✅ Embedding model ready!")


def _get_chroma_client(db_path: str) -> chromadb.PersistentClient:
    """
    Returns a ChromaDB client that saves data to disk.
    PersistentClient = data survives after you restart the server.
    """
    return chromadb.PersistentClient(path=str(db_path))


def embed_and_store(
    chunks: List[Dict],
    collection_name: str,
    db_path: str,
    batch_size: int = 100
) -> None:
    """
    Embeds a list of chunks and stores them in ChromaDB.

    Args:
        chunks: List of {"text": "...", "metadata": {...}} dicts
        collection_name: Name of the ChromaDB collection
        db_path: Where to save the ChromaDB files on disk
        batch_size: Process this many chunks at a time (avoids memory issues)
    """
    if not chunks:
        print("⚠️  No chunks to embed.")
        return

    client = _get_chroma_client(db_path)

    # get_or_create_collection: if collection exists, reuse it; else create new
    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}  # Use cosine similarity for search
    )

    print(f"\n🔢 Embedding {len(chunks)} chunks into '{collection_name}'...")

    # Process in batches to avoid memory issues with large books
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]

        texts = [c["text"] for c in batch]
        metadatas = [c["metadata"] for c in batch]

        # Create unique IDs for each chunk
        # Format: source_filename_chunkIndex
        ids = [
            f"{c['metadata'].get('source', 'doc')}_{i + j}"
            for j, c in enumerate(batch)
        ]

        # ← THIS IS THE MAGIC STEP: convert text to numbers
        embeddings = _model.encode(texts, show_progress_bar=False).tolist()

        # Store in ChromaDB: embeddings + original text + metadata
        collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,       # Original text (returned when searching)
            metadatas=metadatas    # Book, chapter, page info (for citations)
        )

        print(f"  ✓ Batch {i // batch_size + 1}: stored chunks {i}–{i + len(batch) - 1}")

    total = collection.count()
    print(f"\n✅ Done! '{collection_name}' now has {total} total chunks stored.")


def embed_academic_chunks(chunks: List[Dict]) -> None:
    """Shortcut: embed textbook chunks into the academic collection."""
    embed_and_store(chunks, ACADEMIC_COLLECTION, str(ACADEMIC_CHROMA_DIR))


def embed_school_chunks(chunks: List[Dict]) -> None:
    """Shortcut: embed school data chunks into the school collection."""
    embed_and_store(chunks, SCHOOL_COLLECTION, str(SCHOOL_CHROMA_DIR))


def search(
    query: str,
    collection_name: str,
    db_path: str,
    top_k: int = 4
) -> List[Dict]:
    """
    Searches ChromaDB for the top_k most relevant chunks for a query.

    Returns a list of dicts:
    [
        {
            "text": "Photosynthesis is the process...",
            "metadata": {"book": "Science Class 10", "chapter": "Life Processes", "page": 95},
            "score": 0.87   ← similarity score (1.0 = perfect match)
        },
        ...
    ]
    """
    client = _get_chroma_client(db_path)

    try:
        collection = client.get_collection(collection_name)
    except Exception:
        print(f"⚠️  Collection '{collection_name}' not found. Have you ingested any data?")
        return []

    # Embed the question using the same model
    query_embedding = _model.encode([query]).tolist()

    # Search ChromaDB
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    # Format results
    formatted = []
    if results["documents"] and results["documents"][0]:
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            formatted.append({
                "text": doc,
                "metadata": meta,
                "score": round(1 - dist, 3)  # Convert distance to similarity score
            })

    return formatted


def search_academic(query: str, top_k: int = 4) -> List[Dict]:
    """Shortcut: search the academic (textbook) collection."""
    return search(query, ACADEMIC_COLLECTION, str(ACADEMIC_CHROMA_DIR), top_k)


def search_school(query: str, top_k: int = 4) -> List[Dict]:
    """Shortcut: search the school intelligence collection."""
    return search(query, SCHOOL_COLLECTION, str(SCHOOL_CHROMA_DIR), top_k)


def get_collection_stats() -> Dict:
    """Returns how many chunks are stored in each collection."""
    stats = {}
    for name, path in [
        (ACADEMIC_COLLECTION, ACADEMIC_CHROMA_DIR),
        (SCHOOL_COLLECTION, SCHOOL_CHROMA_DIR)
    ]:
        try:
            client = _get_chroma_client(str(path))
            col = client.get_collection(name)
            stats[name] = col.count()
        except Exception:
            stats[name] = 0
    return stats
