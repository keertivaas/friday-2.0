"""
FRIDAY 2.0 - Synthesis Schemas & Guided Validation
Defines strict Pydantic data models for structured executive briefings,
Hero Card validation, and Agentic Critic evaluation.
Falls back gracefully to dataclasses if pydantic is not present.
"""

from typing import Dict, Any, List, Optional
try:
    from pydantic import BaseModel, Field
    PYDANTIC_AVAILABLE = True
except ImportError:
    PYDANTIC_AVAILABLE = False
    # Graceful fallback shim
    class BaseModel:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)
        def dict(self):
            return self.__dict__
        def model_dump(self):
            return self.__dict__

    def Field(*args, **kwargs):
        return kwargs.get("default", None)

class HeroStorySchema(BaseModel):
    """Schema for 'One Thing You Should Know' Hero Card."""
    title: str = Field(..., description="High-impact headline")
    why_it_matters: str = Field(..., description="Content-first contextual takeaway")
    key_points: List[str] = Field(default_factory=list, description="Bullet points summarizing the core event")
    category: str = Field(default="ai", description="Primary category: ai, macro, tech, etc.")
    source: str = Field(default="", description="Publishing newsroom or source")
    url: str = Field(default="", description="Direct link to source article")
    consensus_score: float = Field(default=8.5, description="Composite score from 3-Model Committee")
    committee_verdict: str = Field(default="", description="Mixture-of-Judges scoring breakdown")

class BriefingItemSchema(BaseModel):
    """Schema for individual briefing items under dynamic categories."""
    id: str = Field(default="", description="Unique identifier or hash")
    title: str = Field(..., description="Headline of the story")
    takeaway: str = Field(..., description="Entity-specific analytical takeaway")
    category: str = Field(..., description="Category: world, india, ai, tamil_nadu, etc.")
    source: str = Field(default="", description="Source newsroom")
    url: str = Field(default="", description="Article URL")

class CriticEvaluationSchema(BaseModel):
    """Schema for Agentic Critic inspection and self-reflection."""
    is_approved: bool = Field(default=True, description="Whether the briefing passes all executive criteria")
    score: float = Field(default=9.0, description="Overall quality score (0-10)")
    critique: str = Field(default="", description="Evaluation summary")
    anti_triviality_passed: bool = Field(default=True, description="No routine park cleanups or statues in top cards")
    weather_severity_acknowledged: bool = Field(default=True, description="Severe weather warnings elevated if present")
    tone_passed: bool = Field(default=True, description="Concise, executive, non-generic tone")
    suggested_edits: List[str] = Field(default_factory=list, description="Specific feedback points for refinement")

class MarketCausalAttributionSchema(BaseModel):
    """Schema for Market Causal Attribution ('Why It Moved')."""
    symbol: str = Field(..., description="Asset or index ticker (e.g., ^NSEI, GC=F)")
    name: str = Field(..., description="Name of the asset or index")
    pct_change: float = Field(..., description="Percentage change (+/-)")
    primary_catalyst: str = Field(..., description="Root cause: rate guidance, institutional flows, crude surge, safe-haven flow")
    causal_explanation: str = Field(..., description="Concise sentence explaining why the asset moved")
    corporate_trigger: Optional[str] = Field(default=None, description="Earnings beats/misses, dividend, guidance change if applicable")

class MTechResearchItemSchema(BaseModel):
    """Schema for MTech & Frontier AI Research Radar item with 2-bullet guided distillation."""
    title: str = Field(..., description="Paper or model title")
    arxiv_id: str = Field(default="", description="arXiv ID or model identifier")
    what_happened: str = Field(..., description="Bullet 1: Core algorithmic contribution or architecture innovation")
    why_it_matters_for_mtech: str = Field(..., description="Bullet 2: Pedagogical & applied relevance to MTech AI & engineering career")
    url: str = Field(default="", description="Link to paper or repository")
    relevance_score: float = Field(default=8.0, description="Semantic affinity to AI research vector")

class ExecutiveBriefingSchema(BaseModel):
    """Complete structured executive briefing schema."""
    briefing_id: str = Field(..., description="e.g. morning_2026-09-24")
    briefing_type: str = Field(default="morning", description="morning or evening")
    timestamp_ist: str = Field(..., description="Execution timestamp in IST")
    hero_story: Optional[HeroStorySchema] = Field(default=None, description="One Thing You Should Know")
    sections: Dict[str, List[BriefingItemSchema]] = Field(default_factory=dict, description="Categorized items")
    market_summary: str = Field(default="", description="Narrative macro and commodities overview")
    weather_advisory: str = Field(default="", description="Chennai weather and commute telemetry")
    critic_evaluation: Optional[CriticEvaluationSchema] = Field(default=None, description="Critic agent self-reflection")
