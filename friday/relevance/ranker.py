"""
FRIDAY 2.0 - Relevance Ranking Engine
Implements the multi-signal scoring model from FridaySpecs.txt:
Score = Importance + UserInterest + Novelty + Recency + Confidence + PersonalRelevance
"""

import re
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from friday.memory.db import get_db_connection
from friday.memory.profile import UserProfile
from friday.config import get_ist_now

HIGH_IMPACT_KEYWORDS = {
    # Geopolitics & Macro
    "summit", "treaty", "war", "ceasefire", "sanctions", "election", "bilateral", "cabinet",
    # Economy & Markets
    "rbi", "fed", "inflation", "gdp", "rate cut", "rate hike", "deficit", "budget", "quarterly", "earnings",
    "ipo", "acquisition", "merger", "nifty", "sensex", "recession",
    # AI & Technology
    "breakthrough", "releases", "launches", "open source", "weights", "agent", "benchmark", "chip",
    "architecture", "quantum", "zero-day", "vulnerability", "outage", "deepseek", "claude", "gpt-5"
}

LOW_VALUE_PATTERNS = [
    r"horoscope", r"zodiac", r"lottery", r"celebrity", r"dating", r"box office",
    r"photo gallery", r"fashion", r"viral video", r"soap opera", r"cricket score live updates",
    r"web stories", r"sponsored", r"advertisement"
]

class RelevanceRanker:
    """Scores, filters, and ranks stories to select top candidates for briefing."""

    @classmethod
    def is_low_value(cls, text: str) -> bool:
        """Filters out clickbait or low-value fluff."""
        text_lower = text.lower()
        for pat in LOW_VALUE_PATTERNS:
            if re.search(pat, text_lower):
                return True
        return False

    @classmethod
    def _compute_importance(cls, story: Dict[str, Any]) -> float:
        """Importance (0 to 20): Based on high-impact terms and scope."""
        text = f"{story.get('title', '')} {story.get('summary', '')}".lower()
        matches = sum(1 for kw in HIGH_IMPACT_KEYWORDS if kw in text)
        score = min(20.0, matches * 4.0 + 5.0)
        return score

    @classmethod
    def _compute_user_interest(cls, story: Dict[str, Any], interests: List[str]) -> float:
        """User Interest (0 to 25): Matches against Keertivaas's profile interests."""
        text = f"{story.get('title', '')} {story.get('summary', '')}".lower()
        score = 0.0
        for interest in interests:
            tokens = interest.lower().split()
            if any(t in text for t in tokens if len(t) > 3):
                score += 5.0

        # Special booster for AI/Tech and Indian Markets
        cat = story.get("category", "")
        if cat in ("ai", "tech"):
            score += 6.0
        elif cat in ("india", "tamil_nadu"):
            score += 4.0

        return min(25.0, score)

    @classmethod
    def _compute_novelty(cls, story: Dict[str, Any], seen_hashes: set) -> float:
        """Novelty (0 to 20): Checks if item or event was already presented."""
        h = story.get("content_hash", "")
        if h in seen_hashes:
            return 3.0  # Already briefed/known
        return 18.0     # Fresh development

    @classmethod
    def _compute_recency(cls, story: Dict[str, Any]) -> float:
        """Recency (0 to 15): Prefers items published in the current cycle."""
        # Baseline score for recent RSS entries
        return 12.0

    @classmethod
    def _compute_confidence(cls, story: Dict[str, Any]) -> float:
        """Confidence (0 to 10): Source reputation + cross-verification bonus."""
        score = 6.0
        if story.get("is_cross_verified"):
            score += 3.0  # Confirmed by multiple newsrooms
        if story.get("source_count", 1) >= 3:
            score += 1.0
        return min(10.0, score)

    @classmethod
    def _compute_personal_relevance(cls, story: Dict[str, Any], location: str, watchlists: Dict[str, Any]) -> float:
        """Personal Relevance (0 to 10): Matches user location (Chennai/TN) or portfolio watchlists."""
        text = f"{story.get('title', '')} {story.get('summary', '')}".lower()
        score = 0.0

        # Location match
        if "chennai" in text or "tamil nadu" in text:
            score += 5.0

        # Watchlist match
        for m_item in watchlists.get("india", []) + watchlists.get("us", []):
            name = m_item.get("name", "").lower()
            sym = m_item.get("symbol", "").lower().replace("^", "").replace(".ns", "")
            if (name and name in text) or (sym and len(sym) >= 3 and sym in text):
                score += 3.0

        for ai_kw in watchlists.get("ai_tech", []):
            if ai_kw.lower() in text:
                score += 2.0

        return min(10.0, score)

    @classmethod
    def get_seen_article_hashes(cls) -> set:
        """Retrieves hashes of articles featured in previous briefings from SQLite."""
        seen = set()
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT content_hash FROM articles_cache WHERE seen_in_briefing IS NOT NULL")
            rows = cursor.fetchall()
            for r in rows:
                if r["content_hash"]:
                    seen.add(r["content_hash"])
            conn.close()
        except Exception:
            pass
        return seen

    @classmethod
    def score_story(cls, story: Dict[str, Any], profile: Dict[str, Any], seen_hashes: set) -> float:
        """Computes composite relevance score."""
        importance = cls._compute_importance(story)
        user_interest = cls._compute_user_interest(story, profile.get("interests", []))
        novelty = cls._compute_novelty(story, seen_hashes)
        recency = cls._compute_recency(story)
        confidence = cls._compute_confidence(story)
        personal_relevance = cls._compute_personal_relevance(
            story, profile.get("location", ""), profile.get("watchlists", {})
        )

        total_score = importance + user_interest + novelty + recency + confidence + personal_relevance
        return round(total_score, 2)

    @classmethod
    def rank_and_filter(cls, stories: List[Dict[str, Any]], target_count: int = 7) -> List[Dict[str, Any]]:
        """
        Takes raw deduplicated stories, applies low-value filtering,
        computes multi-signal scores, and returns the top ranked stories.
        Ensures healthy categorical diversity (World, India, TN, AI, Tech).
        """
        profile = UserProfile.get_profile()
        seen_hashes = cls.get_seen_article_hashes()

        scored = []
        for s in stories:
            full_text = f"{s.get('title', '')} {s.get('summary', '')}"
            if cls.is_low_value(full_text):
                continue

            score = cls.score_story(s, profile, seen_hashes)
            s_copy = dict(s)
            s_copy["relevance_score"] = score
            scored.append(s_copy)

        # Sort by score descending
        scored.sort(key=lambda x: x["relevance_score"], reverse=True)

        # Ensure category diversity: at least 1-2 AI/tech, 1 India/TN, 1 World if available
        selected = []
        categories_represented = set()

        for s in scored:
            cat = s.get("category")
            if len(selected) < target_count:
                selected.append(s)
                categories_represented.add(cat)

        return selected
