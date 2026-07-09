import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Add backend directory to system path
sys.path.append(str(Path(__file__).parent))

from api.chat import router as chat_router
from api.voice import router as voice_router
from api.eligibility import router as eligibility_router

app = FastAPI(
    title="AI-Powered Public Service Information Assistant API",
    description="Backend API powering the public service scheme advisor, voice interfaces, and eligibility checks.",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(chat_router, prefix="/api")
app.include_router(voice_router, prefix="/api")
app.include_router(eligibility_router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "Public Service Information Assistant API is running!",
        "endpoints": {
            "chat": "POST /api/chat",
            "eligibility_check": "POST /api/eligibility/check",
            "stt": "POST /api/voice/stt",
            "tts": "POST /api/voice/tts"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "ok"}
