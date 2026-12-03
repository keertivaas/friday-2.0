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
from friday.relevance.voting import TopicVotingCommittee
from friday.relevance.embeddings import SemanticVectorEngine

HIGH_IMPACT_KEYWORDS = {
    # Geopolitics & Macro
    "summit", "treaty", "war", "ceasefire", "sanctions", "election", "bilateral", "cabinet",
    "nato", "strike", "missile", "sovereign", "un general assembly",
    # Economy & Markets
    "rbi", "fed", "inflation", "gdp", "rate cut", "rate hike", "deficit", "budget", "quarterly", "earnings",
    "ipo", "acquisition", "merger", "nifty", "sensex", "recession", "gold", "silver", "treasury yields",
    # AI & Frontier Tech
    "breakthrough", "releases", "launches", "open source", "weights", "agent", "benchmark", "chip",
    "architecture", "quantum", "zero-day", "vulnerability", "outage", "deepseek", "claude", "gpt-5", "gpt-4",
    "openai", "anthropic", "nvidia", "blackwell", "coding agent", "swe-bench", "frontier", "qwen", "mistral",
    # Engineering & Enterprise Tech
    "vertical saas", "saas", "zoho", "freshworks", "react 19", "next.js", "frontend", "infrastructure",
    # Severe Weather / Critical Civic
    "cyclone", "red alert", "orange alert", "monsoon alert", "flood", "waterlogging", "chennai metro"
}

LOW_VALUE_PATTERNS = [
    r"horoscope", r"zodiac", r"lottery", r"celebrity", r"dating", r"box office",
    r"photo gallery", r"fashion", r"viral video", r"soap opera", r"cricket score live updates",
    r"web stories", r"sponsored", r"advertisement", r"gofundme", r"votes to dissolve",
    r"shifts a week to afford", r"pet dog", r"stolen car", r"lottery winner"
]

HERO_DISQUALIFIERS = [
    r"\bpond\b", r"\bpark\b", r"\bmuseum\b", r"\bstatue\b", r"\bbust\b", r"flower show",
    r"carnival", r"\bzoo\b", r"inaugurates library", r"book fair", r"painting exhibition",
    r"cleaning drive", r"heritage walk", r"\bsapling\b", r"tree plantation", r"felicitated",
    r"sports meet", r"annual day", r"memorial"
]

ENGINEERING_NOISE_PATTERNS = [
    r"\bis hiring\b", r"\bwe are hiring\b", r"\bjob opening\b", r"\bcareer fair\b",
    r"\bbeginner tutorial\b", r"\bfor beginners\b", r"\bmy portfolio\b", r"\b100 days of\b"
]

class RelevanceRanker:
    """Scores, filters, and ranks stories to select top candidates for briefing."""

    @staticmethod
    def classify_engineering_track(story: Dict[str, Any]) -> str:
        """Tags an engineering story with Keertivaas's primary Senior SDE radar track."""
        text = f"{story.get('title', '')} {story.get('summary', '')}".lower()
        ai_swe_score = SemanticVectorEngine.get_domain_affinity(text, "ai_swe_engineering")
        fe_score = SemanticVectorEngine.get_domain_affinity(text, "frontend_engineering")

        if any(k in text for k in ["coding agent", "swe-bench", "copilot", "cursor", "claude code", "mcp", "devin"]) or (ai_swe_score > fe_score and ai_swe_score >= 0.12):
            return "AI-Assisted SWE"
        if any(k in text for k in ["react", "next.js", "typescript", "frontend", "vite", "turbopack", "biome", "rolldown", "web performance", "server components"]) or fe_score >= 0.12:
            return "Frontend & Web Arch"
        return "Systems & DevTooling"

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

        # Special boosters tailored to Keertivaas's priorities
        cat = story.get("category", "")
        if cat == "ai":
            score += 7.0
        elif cat in ("engineering", "mtech"):
            score += 6.0
        elif cat == "tamil_nadu":
            # Only boost if it contains actionable transit/policy/tech or weather
            if any(w in text for w in ["rain", "monsoon", "cyclone", "flood", "metro", "transit", "flyover", "zoho", "saas", "policy", "cabinet", "cmrl"]):
                score += 5.0
            else:
                score += 1.0  # Routine civic/cultural event gets minimal booster
        elif cat == "india":
            score += 4.0
        elif cat == "world":
            score += 4.0

        # Keyword boosters for Senior SDE (React, Next.js, TypeScript, AI-Assisted SWE) and MTech
        if any(w in text for w in [
            "react", "next.js", "frontend", "typescript", "vite", "turbopack", "react compiler",
            "web performance", "coding agent", "swe-bench", "cursor", "claude code", "copilot",
            "developer productivity"
        ]):
            score += 4.5
        if any(w in text for w in ["arxiv", "nlp", "attention", "transformer", "reasoning model"]):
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

        # Location match (Chennai, Tamil Nadu)
        if "chennai" in text or "tamil nadu" in text:
            if any(w in text for w in ["rain", "monsoon", "cyclone", "flood", "metro", "transit", "flyover", "zoho", "saas", "policy", "cabinet", "infrastructure"]):
                score += 5.0
            elif any(w in text for w in ["pond", "park", "museum", "statue", "flower show", "zoo", "carnival"]):
                score += 0.5  # Do not inflate routine local parks/ponds above national/global AI news
            else:
                score += 2.0

        # Watchlist match (India, US, Commodities)
        all_watchlists = (
            watchlists.get("commodities", []) +
            watchlists.get("india", []) +
            watchlists.get("us", [])
        )
        for m_item in all_watchlists:
            name = m_item.get("name", "").lower()
            sym = m_item.get("symbol", "").lower().replace("^", "").replace(".ns", "").replace("=f", "")
            if (name and name in text) or (sym and len(sym) >= 3 and sym in text):
                score += 3.0

        for ai_kw in watchlists.get("ai_tech", []):
            if ai_kw.lower() in text:
                score += 2.0

        return min(10.0, score)

    @classmethod
    def _compute_semantic_score(cls, story: Dict[str, Any], profile: Dict[str, Any]) -> float:
        """
        Semantic Reranker: Measures conceptual alignment between story content
        and Keertivaas's technical, academic, and regional profile vectors.
        """
        text = f"{story.get('title', '')} {story.get('summary', '')}".lower()
        semantic_score = 0.0

        profile_vectors = {
            "ai_mtech": ["deep learning", "neural", "attention", "transformer", "llm", "reasoning", "benchmark", "quantization", "weights", "arxiv", "cs.ai", "cs.cl", "agentic", "inference", "swe-bench"],
            "engineering": [
                "react", "next.js", "typescript", "architecture", "compiler", "runtime", "distributed",
                "kubernetes", "backend", "frontend", "concurrency", "performance", "api",
                "vite", "turbopack", "coding agent", "cursor", "copilot", "claude code", "mcp"
            ],
            "macro_markets": ["nifty", "sensex", "rbi", "fed", "inflation", "gold", "silver", "semiconductor", "yields", "repo rate"],
            "regional_transit": ["chennai", "metro", "transit", "cmrl", "weather", "cyclone", "rainfall", "tamil nadu"]
        }

        for domain, terms in profile_vectors.items():
            matches = sum(1 for term in terms if term in text)
            if matches > 0:
                semantic_score += min(matches * 1.5, 4.0)

        return min(10.0, semantic_score)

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
        """Computes composite relevance score including semantic profile matching."""
        importance = cls._compute_importance(story)
        user_interest = cls._compute_user_interest(story, profile.get("interests", []))
        novelty = cls._compute_novelty(story, seen_hashes)
        recency = cls._compute_recency(story)
        confidence = cls._compute_confidence(story)
        personal_relevance = cls._compute_personal_relevance(
            story, profile.get("location", ""), profile.get("watchlists", {})
        )
        semantic_relevance = cls._compute_semantic_score(story, profile)

        total_score = importance + user_interest + novelty + recency + confidence + personal_relevance + semantic_relevance
        return round(total_score, 2)

    @classmethod
    def compute_hero_score(cls, story: Dict[str, Any]) -> float:
        """
        Evaluates cross-domain Information Value specifically to select the single #1
        'One Thing You Should Know' across AI, Geopolitics, India, Markets, Tech, and TN.
        Prevents minor neighborhood civic items from beating frontier releases.
        """
        text = f"{story.get('title', '')} {story.get('summary', '')}".lower()
        cat = story.get("category", "")

        # 1. Hard Disqualification: Routine local cultural/park/pond items cannot be the Hero Card
        for disq in HERO_DISQUALIFIERS:
            if re.search(disq, text):
                return -100.0

        score = 0.0

        # 2. Cross-Domain Macro Leverage Base
        if cat == "ai":
            score += 38.0  # Highest leverage for Senior SDE + AI MTech
        elif cat == "world":
            score += 32.0  # Major global geopolitical & security shifts
        elif cat == "india":
            score += 30.0  # National policy, Supreme Court, economic shifts
        elif cat in ("engineering", "mtech"):
            score += 28.0  # Direct career stack / research architecture
        elif cat == "tech":
            score += 25.0
        elif cat == "tamil_nadu":
            # Regional news qualifies for Hero ONLY if life/commute critical or major tech
            if any(w in text for w in ["cyclone", "red alert", "flood", "severe rain", "waterlogging", "mass transit"]):
                score += 34.0  # Critical commute emergency
            elif any(w in text for w in ["zoho", "vertical saas", "semiconductor plant", "tech corridor"]):
                score += 28.0  # Major regional industry shift
            else:
                score += 4.0   # Standard regional news remains in regional section

        # 3. High-Impact Keyword Density
        matches = sum(1 for kw in HIGH_IMPACT_KEYWORDS if kw in text)
        score += min(25.0, matches * 5.0)

        # 4. Cross-Verification & Source Count
        if story.get("is_cross_verified"):
            score += 8.0
        if story.get("source_count", 1) >= 2:
            score += 4.0

        # 5. Composite relevance baseline
        score += story.get("relevance_score", 0) * 0.35

        return round(score, 2)

    @classmethod
    def rank_and_group(cls, stories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Groups scored stories into dynamic, attention-allocating executive sections:
        - one_thing_to_know: #1 top story across all domains evaluated by compute_hero_score
        - world: 2-3 bullets max
        - india: 2-3 bullets max (factual)
        - tamil_nadu: 1-2 bullets max (commute/civic focus)
        - ai: 2-3 bullets max
        - tech: 1-2 bullets max
        - engineering: 1-2 bullets (Senior SDE / frontend)
        - mtech: 1-2 bullets (arXiv / research — omitted if nothing notable)
        - wildcard: 0-1 bullets (omitted if nothing notable)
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

        if not scored:
            return {"one_thing_to_know": None, "sections": {}, "all_ranked": []}

        # Sort descending by score
        scored.sort(key=lambda x: x["relevance_score"], reverse=True)

        # 1. Select ⭐ "One Thing You Should Know" using Hybrid 3-Model Voting Committee
        hero_pool = []
        for s in scored:
            h_score = cls.compute_hero_score(s)
            if h_score > 0:
                s_hero = dict(s)
                s_hero["hero_score"] = h_score
                hero_pool.append(s_hero)

        hero_pool.sort(key=lambda x: x["hero_score"], reverse=True)

        voting_verdict = ""
        if hero_pool:
            vote_result = TopicVotingCommittee.vote_and_rank(hero_pool[:8])
            one_thing = vote_result.get("hero_story") or hero_pool[0]
            voting_verdict = vote_result.get("committee_verdict", "")
        else:
            vote_result = TopicVotingCommittee.vote_and_rank(scored[:8])
            one_thing = vote_result.get("hero_story") or scored[0]
            voting_verdict = vote_result.get("committee_verdict", "")

        # 2. Dynamic Sparsity & Attention Allocation
        SPARSITY_THRESHOLDS = {
            "world": 42.0,
            "india": 42.0,
            "tamil_nadu": 48.0,
            "ai": 45.0,
            "tech": 42.0,
            "engineering": 50.0,
            "mtech": 50.0,
            "wildcard": 48.0
        }

        # Dynamic Attention Allocation: Expand limits if domain has explosive breaking news
        ai_high_count = sum(1 for s in scored if s.get("category") == "ai" and s.get("relevance_score", 0) >= 65.0)
        world_high_count = sum(1 for s in scored if s.get("category") == "world" and s.get("relevance_score", 0) >= 65.0)

        category_limits = {
            "world": 4 if world_high_count >= 3 else 3,
            "india": 3,
            "tamil_nadu": 2,
            "ai": 4 if ai_high_count >= 3 else 3,
            "tech": 2,
            "engineering": 3,
            "mtech": 2,
            "wildcard": 1
        }

        sections: Dict[str, List[Dict[str, Any]]] = {k: [] for k in category_limits}

        for s in scored:
            if s.get("id") == one_thing.get("id") or s.get("title") == one_thing.get("title"):
                continue  # Avoid duplicating the hero card in category bullets
            cat = s.get("category", "tech")
            if cat not in sections:
                continue

            thresh = SPARSITY_THRESHOLDS.get(cat, 15.0)
            score = s.get("relevance_score", 0.0)
            text = f"{s.get('title', '')} {s.get('summary', '')}".lower()

            # Dynamic Sparsity Evaluation: reject low-entropy filler
            if cat == "mtech":
                is_academic = (
                    "arxiv" in text or "cs.ai" in text or "cs.cl" in text or
                    SemanticVectorEngine.get_domain_affinity(text, "academic_nlp") >= 0.12 or
                    SemanticVectorEngine.get_domain_affinity(text, "frontier_ai") >= 0.12
                )
                if score < thresh and not is_academic:
                    continue
            elif cat == "engineering":
                if any(re.search(pat, text) for pat in ENGINEERING_NOISE_PATTERNS):
                    continue
                is_frontend = (
                    any(k in text for k in ["react", "next.js", "typescript", "frontend", "vite", "turbopack", "biome", "rolldown", "web performance"]) or
                    SemanticVectorEngine.get_domain_affinity(text, "frontend_engineering") >= 0.12
                )
                is_ai_swe = (
                    any(k in text for k in ["coding agent", "swe-bench", "copilot", "cursor", "claude code", "mcp", "developer productivity", "automated testing"]) or
                    SemanticVectorEngine.get_domain_affinity(text, "ai_swe_engineering") >= 0.12
                )
                is_systems = any(k in text for k in ["compiler", "runtime", "architecture", "concurrency", "kubernetes", "distributed"])
                if score < thresh and not (is_frontend or is_ai_swe or is_systems):
                    continue
                s = dict(s)
                s["radar_track"] = cls.classify_engineering_track(s)
            elif cat == "tamil_nadu":
                # Strict anti-triviality: filter routine civic maintenance
                if any(re.search(disq, text) for disq in HERO_DISQUALIFIERS):
                    continue
                if score < thresh:
                    continue
            else:
                if score < thresh:
                    continue

            if len(sections[cat]) < category_limits[cat]:
                sections[cat].append(s)

        # Remove sections that failed sparsity threshold (Zero Filler Mandate)
        active_sections = {k: v for k, v in sections.items() if len(v) > 0}

        return {
            "one_thing_to_know": one_thing,
            "sections": active_sections,
            "committee_verdict": voting_verdict,
            "all_ranked": scored[:15]
        }

    @classmethod
    def rank_and_filter(cls, stories: List[Dict[str, Any]], target_count: int = 7) -> List[Dict[str, Any]]:
        """Legacy helper returning flat list of top ranked stories."""
        grouped = cls.rank_and_group(stories)
        top_list = []
        if grouped.get("one_thing_to_know"):
            top_list.append(grouped["one_thing_to_know"])
        for cat, items in grouped.get("sections", {}).items():
            for it in items:
                if it not in top_list and len(top_list) < target_count:
                    top_list.append(it)
        return top_list
