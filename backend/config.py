import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file (where you put your Groq API key)
load_dotenv()

# ─── API Keys ────────────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# ─── Directory Paths ─────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent  # schoolgpt/backend/

DATA_DIR = BASE_DIR / "data"
TEXTBOOKS_DIR = DATA_DIR / "textbooks"       # Part 1: CBSE PDFs
SCHOOL_DATA_DIR = DATA_DIR / "school_data"  # Part 2: Excel, CSVs, school PDFs

CHROMA_DIR = BASE_DIR / "chroma_db"
ACADEMIC_CHROMA_DIR = CHROMA_DIR / "academic"   # Vector DB for textbooks
SCHOOL_CHROMA_DIR = CHROMA_DIR / "school"       # Vector DB for school data

# Create directories if they don't exist
for d in [TEXTBOOKS_DIR, SCHOOL_DATA_DIR, ACADEMIC_CHROMA_DIR, SCHOOL_CHROMA_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ─── Embedding Model ──────────────────────────────────────────────────────────
# This model runs 100% locally. First run downloads ~90MB.
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ─── ChromaDB Collection Names ───────────────────────────────────────────────
ACADEMIC_COLLECTION = "cbse_textbooks"
SCHOOL_COLLECTION = "school_intelligence"

# ─── Chunking Settings ───────────────────────────────────────────────────────
# CHUNK_SIZE: how many characters per chunk
# Bigger = more context per chunk, but slower search
# CHUNK_OVERLAP: how many characters overlap between chunks
# Overlap prevents answers from being split across chunk boundaries
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

# ─── Retrieval Settings ──────────────────────────────────────────────────────
# How many chunks to retrieve when answering a question
TOP_K_RESULTS = 4

GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")  # Default Groq model


