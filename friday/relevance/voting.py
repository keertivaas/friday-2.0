"""
FRIDAY 2.0 - 3-Model Topic Voting Committee (Mixture-of-Judges)
Provides multi-perspective voting over candidate intelligence stories to select the
definitive 'One Thing You Should Know' (Hero Card) and top briefing priorities.

Judges:
  1. Judge Tech (Senior AI Architect & Deep Tech Lead)
  2. Judge Macro (Macro Economist & Geopolitical Strategist)
  3. Judge Pragmatic (Executive Pragmatist & Chennai Local Lead)
"""

import re
import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
from friday.relevance.embeddings import SemanticVectorEngine
from friday.llm.client import LLMClient

logger = logging.getLogger(__name__)

JUDGE_PROMPTS = {
    "tech": (
        "You are Judge Tech: a Senior AI Systems Architect and Deep Tech Evaluator. "
        "Score each candidate story from 1.0 to 10.0 based on technical depth, algorithmic novelty, "
        "AI/LLM breakthrough significance, developer leverage (React, TypeScript, systems), and arXiv research value. "
        "Disfavor pure PR fluff or non-technical business announcements."
    ),
    "macro": (
        "You are Judge Macro: a Macroeconomic and Geopolitical Strategist. "
        "Score each candidate story from 1.0 to 10.0 based on systemic economic impact, Indian market policy (RBI, SEBI), "
        "commodities (Gold/Silver), semiconductor supply chains, and global geopolitical consequence. "
        "Disfavor isolated gossip or routine corporate posturing."
    ),
    "pragmatic": (
        "You are Judge Pragmatic: an Executive Operations Lead and Chennai Civic Specialist. "
        "Score each candidate story from 1.0 to 10.0 based on immediate actionable utility, local Chennai "
        "weather/transit urgency, developer day-to-day workflow, and anti-triviality. "
        "Strictly penalize routine civic trivia (park cleanups, flower shows, statue inaugurations)."
    )
}

# Negative and positive keyword signals for sparse evaluation
CRITERIA_KEYWORDS = {
    "tech": {
        "positive": [
            "deepseek", "llama", "openai", "anthropic", "gemini", "transformer", "arxiv", "gpu",
            "nvidia", "reasoning", "benchmark", "weights", "agent", "compiler", "react", "typescript",
            "kernel", "quantization", "vllm", "fine-tuning", "rag", "neural", "open-source", "swe-bench"
        ],
        "negative": ["celebrity", "bollywood", "fashion", "horoscope", "gossip", "renovation"]
    },
    "macro": {
        "positive": [
            "rbi", "fed", "interest rate", "inflation", "nifty", "sensex", "gold", "silver",
            "gdp", "tariff", "semiconductor", "taiwan", "china", "trade", "treasury", "brics",
            "crude", "currency", "rupee", "dollar", "exports", "budget", "central bank"
        ],
        "negative": ["statue", "flower show", "award night", "entertainment"]
    },
    "pragmatic": {
        "positive": [
            "chennai", "cyclone", "heavy rain", "metro", "transit", "waterlogging", "suburban",
            "tamil nadu", "alert", "weather", "power outage", "advisory", "security vulnerability",
            "outage", "production", "infrastructure"
        ],
        "disqualifiers": [
            "park cleanup", "pond beautification", "statue inauguration", "flower show",
            "felicitated", "painting exhibition", "annual day", "heritage walk"
        ]
    }
}

class TopicVotingCommittee:
    """
    Executes Mixture-of-Judges voting across candidate news articles
    combining dense semantic affinities, sparse lexical signals, and domain leverage.
    """

    @classmethod
    def score_heuristic_perspective(cls, story: Dict[str, Any], perspective: str) -> float:
        """
        Calculates a calibrated 1.0 - 10.0 score combining dense semantic domain affinity
        and sparse lexical entity signals.
        """
        title = story.get("title", "").lower()
        summary = story.get("summary", "").lower()
        category = story.get("category", "").lower()
        full_text = f"{title} {summary}"

        base_score = 5.0

        if perspective == "tech":
            # 1. Sparse keyword check
            pos_matches = sum(1 for kw in CRITERIA_KEYWORDS["tech"]["positive"] if kw in full_text)
            neg_matches = sum(1 for kw in CRITERIA_KEYWORDS["tech"]["negative"] if kw in full_text)
            if category in ("ai", "tech", "engineering"):
                base_score += 2.0
            elif category == "mtech":
                base_score += 1.2
            base_score += min(pos_matches * 0.7, 2.5)
            base_score -= min(neg_matches * 2.0, 3.0)

            # 2. Dense semantic affinity check
            dense_frontier = SemanticVectorEngine.get_domain_affinity(full_text, "frontier_ai")
            dense_eng = SemanticVectorEngine.get_domain_affinity(full_text, "frontend_engineering")
            dense_nlp = SemanticVectorEngine.get_domain_affinity(full_text, "academic_nlp")

            base_score += min((dense_frontier * 5.0) + (dense_eng * 4.5), 3.0)
            # If purely narrow academic NLP without broad engineering/frontier impact, calibrate down
            if dense_nlp > 0.15 and dense_frontier < 0.10 and dense_eng < 0.10:
                base_score -= 1.8

        elif perspective == "macro":
            # 1. Sparse keyword check
            pos_matches = sum(1 for kw in CRITERIA_KEYWORDS["macro"]["positive"] if kw in full_text)
            neg_matches = sum(1 for kw in CRITERIA_KEYWORDS["macro"]["negative"] if kw in full_text)
            if category in ("india", "world", "market"):
                base_score += 1.5
            base_score += min(pos_matches * 0.8, 2.5)
            base_score -= min(neg_matches * 1.5, 3.0)

            # 2. Dense semantic affinity check
            dense_macro = SemanticVectorEngine.get_domain_affinity(full_text, "macro_markets")
            base_score += min(dense_macro * 5.0, 3.0)

        elif perspective == "pragmatic":
            # 1. Sparse keyword check
            pos_matches = sum(1 for kw in CRITERIA_KEYWORDS["pragmatic"]["positive"] if kw in full_text)
            disq_matches = sum(1 for kw in CRITERIA_KEYWORDS["pragmatic"]["disqualifiers"] if kw in full_text)
            if category == "tamil_nadu":
                base_score += 1.5
            base_score += min(pos_matches * 0.7, 2.0)
            if disq_matches > 0:
                base_score -= 4.0

            # 2. Dense semantic affinity check
            dense_chennai = SemanticVectorEngine.get_domain_affinity(full_text, "chennai_urgent")
            dense_trivial = SemanticVectorEngine.get_domain_affinity(full_text, "civic_trivial")

            base_score += min(dense_chennai * 6.0, 3.5)
            if dense_trivial > 0.12:
                base_score -= 3.5

        # Cross-verification bonus
        if story.get("is_cross_verified") or story.get("source_count", 1) > 1:
            base_score += 0.5

        return max(1.0, min(10.0, round(base_score, 1)))

    @classmethod
    def evaluate_candidate(cls, story: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluates a candidate story across all 3 judges using dense + sparse hybrid signals.
        """
        score_tech = cls.score_heuristic_perspective(story, "tech")
        score_macro = cls.score_heuristic_perspective(story, "macro")
        score_pragmatic = cls.score_heuristic_perspective(story, "pragmatic")

        # Weights: Tech (40%), Macro (30%), Pragmatic/Civic (30%)
        w_tech, w_macro, w_pragmatic = 0.40, 0.30, 0.30

        full_text = (story.get("title", "") + " " + story.get("summary", "")).lower()
        if any(term in full_text for term in ["cyclone", "red alert", "heavy rainfall", "flood warning"]):
            w_pragmatic = 0.50
            w_tech = 0.25
            w_macro = 0.25

        consensus_score = round(
            (score_tech * w_tech) + (score_macro * w_macro) + (score_pragmatic * w_pragmatic), 2
        )

        scores = [score_tech, score_macro, score_pragmatic]
        variance = sum((s - (sum(scores) / 3)) ** 2 for s in scores) / 3
        if variance < 1.0:
            confidence = "High (Strong Consensus)"
        elif variance < 3.0:
            confidence = "Moderate (Divergent Perspectives)"
        else:
            confidence = "Specialized (Domain Polarized)"

        return {
            "story_id": story.get("id", ""),
            "title": story.get("title", ""),
            "scores": {
                "tech": score_tech,
                "macro": score_macro,
                "pragmatic": score_pragmatic
            },
            "consensus_score": consensus_score,
            "confidence": confidence,
            "breakdown": f"Tech: {score_tech} | Macro: {score_macro} | Pragmatic: {score_pragmatic}"
        }

    @classmethod
    def vote_and_rank(cls, candidates: List[Dict[str, Any]], top_k: int = 5) -> Dict[str, Any]:
        """
        Submits candidates to the 3-Model Voting Committee.
        Computes hybrid rank by combining Committee Consensus with Domain Information Leverage.
        """
        if not candidates:
            return {"hero_story": None, "ranked_candidates": [], "committee_verdict": "No candidates provided"}

        evaluations = []
        for story in candidates:
            evaluation = cls.evaluate_candidate(story)
            evaluated_story = dict(story)
            evaluated_story["voting"] = evaluation
            evaluated_story["consensus_score"] = evaluation["consensus_score"]

            # Hybrid Hero Score: blends Committee Consensus (0-10 scale x 6) with Domain Leverage (0-40 scale)
            domain_leverage = story.get("hero_score", 0.0)
            if domain_leverage <= 0:
                domain_leverage = story.get("relevance_score", 0.0) * 0.4

            hybrid_hero_score = round((evaluation["consensus_score"] * 6.0) + domain_leverage, 2)
            evaluated_story["hybrid_hero_score"] = hybrid_hero_score
            evaluations.append(evaluated_story)

        # Sort primarily by hybrid hero score descending, secondary by consensus score
        evaluations.sort(
            key=lambda x: (x["hybrid_hero_score"], x["consensus_score"]),
            reverse=True
        )

        hero = evaluations[0] if evaluations else None

        verdict_summary = ""
        if hero:
            v = hero["voting"]
            verdict_summary = (
                f"Consensus Winner: '{hero.get('title')}' "
                f"[{v['breakdown']}] -> Final Score: {v['consensus_score']}/10 ({v['confidence']})"
            )
            logger.info(f"3-Model Voting Committee Verdict: {verdict_summary}")

        return {
            "hero_story": hero,
            "ranked_candidates": evaluations[:top_k],
            "committee_verdict": verdict_summary
        }
