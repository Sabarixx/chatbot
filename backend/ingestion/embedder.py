import sys
from pathlib import Path
from typing import List, Dict
import chromadb
from sentence_transformers import SentenceTransformer

# Add parent to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from config import EMBEDDING_MODEL, CHROMA_DIR, SCHEMES_COLLECTION

print("[Loading] Loading sentence transformer embedding model...")
_model = SentenceTransformer(EMBEDDING_MODEL)
print("[Ready] Embedding model ready!")

def _get_chroma_client() -> chromadb.PersistentClient:
    """Returns a Persistent ChromaDB client."""
    return chromadb.PersistentClient(path=str(CHROMA_DIR))

def embed_and_store_schemes(chunks: List[Dict]) -> None:
    """
    Embeds text chunks and stores them in ChromaDB.
    Each chunk should be a dict: {"text": "...", "metadata": {"source": "...", "page": int}}
    """
    if not chunks:
        print("[Warning] No chunks to embed.")
        return

    client = _get_chroma_client()
    collection = client.get_or_create_collection(
        name=SCHEMES_COLLECTION,
        metadata={"hnsw:space": "cosine"}
    )

    print(f"\n[Info] Embedding {len(chunks)} chunks into '{SCHEMES_COLLECTION}'...")
    
    texts = [c["text"] for c in chunks]
    metadatas = [c["metadata"] for c in chunks]
    
    # Generate unique IDs
    ids = [f"{c['metadata'].get('source', 'doc')}_page_{c['metadata'].get('page', 0)}_{i}" for i, c in enumerate(chunks)]
    
    # Encode text chunks
    embeddings = _model.encode(texts, show_progress_bar=False).tolist()
    
    # Upsert
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas
    )
    
    print(f"[Success] Stored {len(chunks)} chunks in collection. Total chunks: {collection.count()}")

def search_schemes(query: str, top_k: int = 4) -> List[Dict]:
    """
    Performs vector similarity search on schemes collection.
    """
    client = _get_chroma_client()
    try:
        collection = client.get_collection(SCHEMES_COLLECTION)
    except Exception:
        print(f"[Warning] Collection '{SCHEMES_COLLECTION}' not found. No documents have been ingested.")
        return []

    if collection.count() == 0:
        return []

    # Encode query
    query_embedding = _model.encode([query]).tolist()
    
    # Query Chroma
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )
    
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
                "score": round(1 - dist, 3)
            })
            
    return formatted

def get_collection_stats() -> int:
    """Returns number of chunks in the collection."""
    try:
        client = _get_chroma_client()
        col = client.get_collection(SCHEMES_COLLECTION)
        return col.count()
    except Exception:
        return 0
