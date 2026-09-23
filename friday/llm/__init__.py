"""
FRIDAY 2.0 - Open Model / Inference Layer
"""

from .client import LLMClient
from .prompts import SYSTEM_PROMPT, MORNING_BRIEF_PROMPT, EVENING_DIFF_PROMPT

__all__ = ["LLMClient", "SYSTEM_PROMPT", "MORNING_BRIEF_PROMPT", "EVENING_DIFF_PROMPT"]
