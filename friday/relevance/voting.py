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
    def _evaluate_with_llm_committee(cls, candidates: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """
        Invokes the 3-Judge Mixture-of-Judges Committee in a single structured JSON pass
        to score candidate stories across Tech, Macro, and Pragmatic axes.
        Returns mapping {story_id: {"tech": float, "macro": float, "pragmatic": float, "reason": str}}.
        """
        if not candidates or not LLMClient.has_live_provider():
            return {}

        candidate_lines = []
        for idx, s in enumerate(candidates):
            sid = str(s.get("id") or f"cand_{idx}")
            cat = s.get("category", "general")
            title = s.get("title", "")[:160]
            summary = s.get("summary", "")[:240]
            candidate_lines.append(f'- id="{sid}" | category={cat} | title="{title}" | summary="{summary}"')

        prompt = (
            "Evaluate the following candidate stories using FRIDAY's 3-Judge Mixture-of-Judges Committee.\n"
            f"1) Judge Tech: {JUDGE_PROMPTS['tech']}\n"
            f"2) Judge Macro: {JUDGE_PROMPTS['macro']}\n"
            f"3) Judge Pragmatic: {JUDGE_PROMPTS['pragmatic']}\n\n"
            "Candidates:\n" + "\n".join(candidate_lines) + "\n\n"
            "Return strictly a JSON object with key 'evaluations' mapping each candidate id to "
            '{"tech": <1.0-10.0>, "macro": <1.0-10.0>, "pragmatic": <1.0-10.0>, "reason": "<concise rationale>"}.'
        )

        parsed = LLMClient.generate_json(prompt, max_tokens=1200)
        if not parsed or not isinstance(parsed.get("evaluations"), dict):
            return {}

        cleaned: Dict[str, Dict[str, Any]] = {}
        for sid, vals in parsed["evaluations"].items():
            if not isinstance(vals, dict):
                continue
            try:
                t = max(1.0, min(10.0, float(vals.get("tech", 5.0))))
                m = max(1.0, min(10.0, float(vals.get("macro", 5.0))))
                p = max(1.0, min(10.0, float(vals.get("pragmatic", 5.0))))
                cleaned[str(sid)] = {
                    "tech": round(t, 1),
                    "macro": round(m, 1),
                    "pragmatic": round(p, 1),
                    "reason": str(vals.get("reason", ""))[:200]
                }
            except (TypeError, ValueError):
                continue
        return cleaned

    @classmethod
    def _compute_consensus_payload(
        cls,
        story: Dict[str, Any],
        score_tech: float,
        score_macro: float,
        score_pragmatic: float,
        reason: str = ""
    ) -> Dict[str, Any]:
        """Builds normalized voting score breakdown and confidence label."""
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

        payload = {
            "story_id": story.get("id", ""),
            "title": story.get("title", ""),
            "scores": {
                "tech": round(score_tech, 1),
                "macro": round(score_macro, 1),
                "pragmatic": round(score_pragmatic, 1)
            },
            "consensus_score": consensus_score,
            "confidence": confidence,
            "breakdown": f"Tech: {round(score_tech, 1)} | Macro: {round(score_macro, 1)} | Pragmatic: {round(score_pragmatic, 1)}"
        }
        if reason:
            payload["reason"] = reason
        return payload

    @classmethod
    def evaluate_candidate(cls, story: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluates a candidate story across all 3 judges using dense + sparse hybrid signals.
        """
        score_tech = cls.score_heuristic_perspective(story, "tech")
        score_macro = cls.score_heuristic_perspective(story, "macro")
        score_pragmatic = cls.score_heuristic_perspective(story, "pragmatic")
        return cls._compute_consensus_payload(story, score_tech, score_macro, score_pragmatic)

    @classmethod
    def vote_and_rank(cls, candidates: List[Dict[str, Any]], top_k: int = 5, use_llm: bool = True) -> Dict[str, Any]:
        """
        Submits candidates to the 3-Model Voting Committee.
        Combines live LLM 3-Judge reasoning (when configured) with calibrated dense+sparse
        guardrails and Domain Information Leverage.
        """
        if not candidates:
            return {"hero_story": None, "ranked_candidates": [], "committee_verdict": "No candidates provided"}

        llm_scores = cls._evaluate_with_llm_committee(candidates[:8]) if use_llm else {}

        evaluations = []
        for idx, story in enumerate(candidates):
            evaluation = cls.evaluate_candidate(story)
            sid = str(story.get("id") or f"cand_{idx}")

            # Blend live LLM Judge scores with deterministic guardrails when available
            if sid in llm_scores:
                ls = llm_scores[sid]
                h_scores = evaluation["scores"]
                blended_tech = (0.65 * ls["tech"]) + (0.35 * h_scores["tech"])
                blended_macro = (0.65 * ls["macro"]) + (0.35 * h_scores["macro"])
                blended_pragmatic = (0.65 * ls["pragmatic"]) + (0.35 * h_scores["pragmatic"])

                # Preserve strict anti-triviality ceiling for disqualified civic items
                full_text = f"{story.get('title', '')} {story.get('summary', '')}".lower()
                if any(dq in full_text for dq in CRITERIA_KEYWORDS["pragmatic"]["disqualifiers"]):
                    blended_pragmatic = min(blended_pragmatic, 3.5)

                evaluation = cls._compute_consensus_payload(
                    story, blended_tech, blended_macro, blended_pragmatic, reason=ls.get("reason", "")
                )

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
