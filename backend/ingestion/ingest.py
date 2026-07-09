import sys
import os
from pathlib import Path

# Add parent to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from ingestion.pdf_loader import load_pdf_as_chunks
from ingestion.embedder import embed_and_store_schemes
from config import KNOWLEDGE_BASE_DIR

def run_ingestion():
    """
    Crawls knowledge_base/schemes/ for PDF files, processes them, and saves embeddings.
    """
    print("[Ingestion] Starting Government Schemes ingestion pipeline...")
    
    if not KNOWLEDGE_BASE_DIR.exists():
        print(f"[Error] Knowledge base directory not found at: {KNOWLEDGE_BASE_DIR}")
        return
        
    pdf_files = list(KNOWLEDGE_BASE_DIR.glob("*.pdf"))
    if not pdf_files:
        print(f"[Info] No PDF files found in {KNOWLEDGE_BASE_DIR}. Please place guidelines PDF files there.")
        return
        
    all_chunks = []
    for pdf_path in pdf_files:
        print(f"[Processing] {pdf_path.name}")
        chunks = load_pdf_as_chunks(str(pdf_path))
        print(f"  * Created {len(chunks)} chunks")
        all_chunks.extend(chunks)
        
    if all_chunks:
        embed_and_store_schemes(all_chunks)
        print(f"[Success] Ingestion pipeline complete! Embedded {len(all_chunks)} chunks.")
    else:
        print("[Warning] No valid chunks extracted.")

if __name__ == "__main__":
    run_ingestion()
