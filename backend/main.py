"""
main.py — FastAPI application entry point

This is the server that powers SchoolGPT.

Endpoints:
  GET  /              → Health check
  GET  /stats         → How many chunks in each ChromaDB collection
  POST /chat          → Main chat endpoint (auto-routes to academic or school)
  POST /upload/pdf    → Upload a new PDF (academic or school)
  POST /upload/excel  → Upload a new Excel/CSV file

Start server with:
  uvicorn main:app --reload --port 8000
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.chat import router as chat_router
from api.upload import router as upload_router
from ingestion.embedder import get_collection_stats

# ─── Create FastAPI app ───────────────────────────────────────────────────────
app = FastAPI(
    title="SchoolGPT API",
    description="AI-powered chatbot for CBSE academic Q&A and school intelligence",
    version="1.0.0"
)

# ─── CORS — allows your HTML frontend to talk to this API ────────────────────
# In production, replace "*" with your actual frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Include routers ─────────────────────────────────────────────────────────
app.include_router(chat_router, prefix="/api")
app.include_router(upload_router, prefix="/api")


from fastapi.staticfiles import StaticFiles
from config import BASE_DIR

# Mount frontend so visiting http://127.0.0.1:8000 directly loads the UI
frontend_dir = BASE_DIR.parent / "frontend"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")
else:
    @app.get("/")
    def root():
        return {
            "message": "SchoolGPT API is running!",
            "docs": "Visit http://localhost:8000/docs for interactive API documentation",
            "endpoints": {
                "chat": "POST /api/chat",
                "upload_pdf": "POST /api/upload/pdf",
                "upload_excel": "POST /api/upload/excel",
                "stats": "GET /api/stats"
            }
        }

