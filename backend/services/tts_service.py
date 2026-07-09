import logging
import os

logger = logging.getLogger(__name__)

try:
    from gtts import gTTS
    HAS_GTTS = True
except ImportError:
    HAS_GTTS = False
    logger.warning("gTTS library not installed. TTS will operate in fallback mock mode.")

def synthesize_text(text: str, output_file_path: str, lang: str = "en") -> bool:
    """
    Converts a text string to an audio file (typically MP3) and saves it to output_file_path.
    
    Parameters:
      text: The message string to speak.
      output_file_path: Absolute destination path for the audio file.
      lang: Target language code, e.g., 'en' or 'hi'.
    """
    if not text:
        logger.warning("Empty text passed to synthesizer.")
        return False

    if not HAS_GTTS:
        # Create a dummy file to avoid downstream errors
        try:
            with open(output_file_path, "wb") as f:
                f.write(b"RIFF$  WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00D\xac\x00\x00D\xac\x00\x00\x01\x00\x08\x00data\x00\x00\x00\x00")
            logger.info("Mock TTS file created successfully.")
            return True
        except Exception as e:
            logger.error(f"Failed to create mock audio file: {e}")
            return False

    try:
        # Standardize language codes (e.g. 'en-US' -> 'en')
        clean_lang = lang.split("-")[0].lower()
        
        # Instantiate gTTS and save to disk
        tts = gTTS(text=text, lang=clean_lang, slow=False)
        tts.save(output_file_path)
        logger.info(f"Audio successfully synthesized to {output_file_path}")
        return True
    except Exception as e:
        logger.error(f"Error during gTTS synthesis: {e}")
        return False
