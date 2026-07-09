import sys
import shutil
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

# Add parent to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from services.stt_service import transcribe_audio
from services.tts_service import synthesize_text

router = APIRouter()

# Create directories for temp voice storage
BASE_DIR = Path(__file__).parent.parent
VOICE_TEMP_DIR = BASE_DIR / "data" / "voice_temp"
TTS_CACHE_DIR = BASE_DIR / "data" / "tts_cache"

for d in [VOICE_TEMP_DIR, TTS_CACHE_DIR]:
    d.mkdir(parents=True, exist_ok=True)

class TTSRequest(BaseModel):
    text: str
    lang: str = "en"

@router.post("/voice/stt")
async def speech_to_text(file: UploadFile = File(...)):
    """
    Accepts an audio file upload and returns the transcribed text transcript.
    """
    suffix = Path(file.filename).suffix or ".wav"
    temp_filename = f"{uuid.uuid4()}{suffix}"
    temp_path = VOICE_TEMP_DIR / temp_filename
    
    # Save uploaded file
    try:
        with open(temp_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
            
        transcript = transcribe_audio(str(temp_path))
        
        # Clean up temp file
        temp_path.unlink(missing_ok=True)
        
        if not transcript:
            raise HTTPException(status_code=500, detail="Failed to transcribe audio.")
            
        return {"transcript": transcript}
        
    except Exception as e:
        temp_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"STT process error: {str(e)}")

@router.post("/voice/tts")
def text_to_speech(request: TTSRequest):
    """
    Accepts a text string and returns the synthesized speech MP3 file.
    """
    filename = f"{uuid.uuid4()}.mp3"
    cache_path = TTS_CACHE_DIR / filename
    
    success = synthesize_text(request.text, str(cache_path), lang=request.lang)
    
    if not success or not cache_path.exists():
        raise HTTPException(status_code=500, detail="Failed to synthesize text to speech.")
        
    return FileResponse(
        path=cache_path,
        media_type="audio/mpeg",
        filename="response.mp3"
    )
