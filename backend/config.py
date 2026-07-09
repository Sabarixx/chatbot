import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# ─── API Keys & Models ────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# Local embedding model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ─── Directory Paths ─────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent  # public-service-assistant/backend/

# Location of source PDF guidelines for government schemes
KNOWLEDGE_BASE_DIR = BASE_DIR.parent / "knowledge_base" / "schemes"

# Local vector database storage
CHROMA_DIR = BASE_DIR / "chroma_db" / "schemes"

# Create directories if they do not exist
KNOWLEDGE_BASE_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

# ─── ChromaDB Settings ───────────────────────────────────────────────────────
SCHEMES_COLLECTION = "public_service_schemes"
