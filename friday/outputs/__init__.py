"""
FRIDAY 2.0 - Output Layer (Email & Voice)
"""

from .email_service import EmailService
from .voice_engine import VoiceEngine
from .audio import AudioBriefingEngine

__all__ = ["EmailService", "VoiceEngine", "AudioBriefingEngine"]
