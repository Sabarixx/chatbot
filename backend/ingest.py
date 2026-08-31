"""
ingest.py — One-click ingestion script

Run this script to:
1. Load all PDFs from data/textbooks/ → embed → store in ChromaDB (academic)
2. Load all files from data/school_data/ → embed → store in ChromaDB (school)

Run this whenever you add new data files.
Usage:
    python ingest.py              # Ingest everything
    python ingest.py --academic   # Only academic textbooks
    python ingest.py --school     # Only school data
"""

import sys
import argparse
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from config import TEXTBOOKS_DIR, SCHOOL_DATA_DIR
from ingestion.pdf_loader import load_all_textbooks
from ingestion.excel_loader import load_all_school_data
from ingestion.embedder import embed_academic_chunks, embed_school_chunks, get_collection_stats


def ingest_academic():
    print("\n" + "="*50)
    print("  PART 1: Ingesting Academic Textbooks")
    print("="*50)

    chunks = load_all_textbooks(str(TEXTBOOKS_DIR))
    if chunks:
        embed_academic_chunks(chunks)
    else:
        print("⚠️  No textbook PDFs found. Add PDFs to:", TEXTBOOKS_DIR)


def ingest_school():
    print("\n" + "="*50)
    print("  PART 2: Ingesting School Data")
    print("="*50)

    chunks, dataframes = load_all_school_data(str(SCHOOL_DATA_DIR))
    if chunks:
        embed_school_chunks(chunks)
    else:
        print("⚠️  No school data files found. Add files to:", SCHOOL_DATA_DIR)


def main():
    parser = argparse.ArgumentParser(description="SchoolGPT Data Ingestion")
    parser.add_argument("--academic", action="store_true", help="Only ingest academic textbooks")
    parser.add_argument("--school", action="store_true", help="Only ingest school data")
    args = parser.parse_args()

    print("\n🎓 SchoolGPT Ingestion Pipeline Starting...\n")

    if args.academic:
        ingest_academic()
    elif args.school:
        ingest_school()
    else:
        # Default: ingest both
        ingest_academic()
        ingest_school()

    # Show final stats
    print("\n" + "="*50)
    print("  Final ChromaDB Stats")
    print("="*50)
    stats = get_collection_stats()
    for collection, count in stats.items():
        print(f"  {collection}: {count} chunks")

    print("\n✅ Ingestion complete! You can now start the server.")
    print("   Run: uvicorn main:app --reload")


if __name__ == "__main__":
    main()
