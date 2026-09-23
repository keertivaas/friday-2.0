"""
FRIDAY 2.0 - Voice Output Engine
Handles Text-to-Speech using pyttsx3 and audio file generation.
"""

import logging
import threading
from typing import Optional

logger = logging.getLogger(__name__)

class VoiceEngine:
    """Manages audio speech synthesis for FRIDAY."""

    _instance = None
    _lock = threading.Lock()

    @classmethod
    def _init_engine(cls):
        try:
            import pyttsx3
            engine = pyttsx3.init()
            voices = engine.getProperty("voices")
            # Select Microsoft Zira or female voice if available
            for v in voices:
                if "zira" in v.name.lower() or "female" in v.name.lower():
                    engine.setProperty("voice", v.id)
                    break
            engine.setProperty("rate", 185)   # Natural conversational speed
            engine.setProperty("volume", 0.9)
            return engine
        except Exception as e:
            logger.warning(f"Could not initialize local pyttsx3 voice engine: {e}")
            return None

    @classmethod
    def speak_async(cls, text: str):
        """Speaks text in a non-blocking daemon thread."""
        def _speak():
            with cls._lock:
                try:
                    engine = cls._init_engine()
                    if engine:
                        engine.say(text)
                        engine.runAndWait()
                        engine.stop()
                except Exception as e:
                    logger.warning(f"Voice playback error: {e}")

        threading.Thread(target=_speak, daemon=True).start()

    @classmethod
    def save_to_file(cls, text: str, output_path: str) -> bool:
        """Saves synthesized speech to an audio file."""
        with cls._lock:
            try:
                engine = cls._init_engine()
                if engine:
                    engine.save_to_file(text, output_path)
                    engine.runAndWait()
                    engine.stop()
                    return True
            except Exception as e:
                logger.error(f"Failed to export voice audio: {e}")
        return False
