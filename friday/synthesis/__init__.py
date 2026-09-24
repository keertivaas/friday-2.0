"""
FRIDAY 2.0 - Research and Synthesis Layer
"""

from .synthesizer import BriefingSynthesizer
from .difference_engine import DifferenceEngine
from .schemas import (
    HeroStorySchema, BriefingItemSchema, CriticEvaluationSchema, ExecutiveBriefingSchema
)

__all__ = [
    "BriefingSynthesizer",
    "DifferenceEngine",
    "HeroStorySchema",
    "BriefingItemSchema",
    "CriticEvaluationSchema",
    "ExecutiveBriefingSchema"
]
