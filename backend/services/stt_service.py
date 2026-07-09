import os
import logging
from pathlib import Path
from groq import Groq
from config import GROQ_API_KEY

logger = logging.getLogger(__name__)

def transcribe_audio(audio_file_path: str) -> str:
    """
    Transcribes an audio file to text using Groq's Whisper API.
    Supports formats like mp3, mp4, mpeg, mpga, m4a, wav, and webm.
    """
    if not GROQ_API_KEY:
        logger.error("GROQ_API_KEY is not set.")
        return ""

    if not os.path.exists(audio_file_path):
        logger.error(f"Audio file not found: {audio_file_path}")
        return ""

    try:
        client = Groq(api_key=GROQ_API_KEY)
        
        # Open and send the audio file to Groq
        with open(audio_file_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                file=audio_file,
                model="whisper-large-v3",
                response_format="json"  # Can also be "text" or "verbose_json"
            )
            
            transcript_text = transcription.text
            logger.info(f"Audio successfully transcribed: {transcript_text[:100]}...")
            return transcript_text
            
    except Exception as e:
        logger.error(f"Error during audio transcription: {e}")
        return ""
