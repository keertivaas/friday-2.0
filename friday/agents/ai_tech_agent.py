"""
FRIDAY 2.0 - AI & Tech Agent
Specialized agent tracking AI models, open-weights, agent architectures, and tech developments.
"""

from typing import Dict, Any, List
from friday.tools.news_feeds import NewsFeedTool
from friday.tools.web_search import WebSearchTool
from friday.relevance.deduplicator import StoryDeduplicator
from friday.relevance.ranker import RelevanceRanker

class AITechAgent:
    """Monitors cutting-edge AI labs, open-source releases, and core tech."""

    @staticmethod
    def get_latest_ai_intelligence(limit: int = 5) -> List[Dict[str, Any]]:
        """Pulls and deduplicates top current AI and Tech news."""
        ai_items = NewsFeedTool.fetch_category("ai", max_items=12)
        tech_items = NewsFeedTool.fetch_category("tech", max_items=12)
        all_items = ai_items + tech_items

        deduped = StoryDeduplicator.deduplicate(all_items)
        ranked = RelevanceRanker.rank_and_filter(deduped, target_count=limit)
        return ranked

    @staticmethod
    def get_engineering_intelligence(limit: int = 3) -> List[Dict[str, Any]]:
        """Pulls and ranks frontend, React, and senior engineering updates."""
        items = NewsFeedTool.fetch_category("engineering", max_items=12)
        deduped = StoryDeduplicator.deduplicate(items)
        ranked = RelevanceRanker.rank_and_filter(deduped, target_count=limit)
        return ranked

    @staticmethod
    def get_mtech_intelligence(limit: int = 3) -> List[Dict[str, Any]]:
        """Pulls and ranks arXiv papers on NLP, LLM architectures, and AI research."""
        items = NewsFeedTool.fetch_category("mtech", max_items=12)
        deduped = StoryDeduplicator.deduplicate(items)
        ranked = RelevanceRanker.rank_and_filter(deduped, target_count=limit)
        return ranked

    @classmethod
    def answer_engineering_query(cls, query: str) -> str:
        """Answers queries on frontend engineering, React ecosystem, AI-assisted SWE, and dev tooling."""
        stories = cls.get_engineering_intelligence(limit=3)
        if stories:
            from friday.synthesis.synthesizer import BriefingSynthesizer
            lines = ["🧑‍💻 Engineering Radar (Senior SDE / Frontend & AI-Assisted SWE):"]
            for s in stories:
                track = s.get("radar_track") or RelevanceRanker.classify_engineering_track(s)
                why = s.get("why_it_matters") or BriefingSynthesizer.generate_why_it_matters(s)
                src = s.get("primary_source") or s.get("source", "Engineering")
                lines.append(f"• [{track}] {s['title']} ({src})\n  Takeaway: {why}")
            return "\n\n".join(lines)
        return "🧑‍💻 Engineering Radar: No disruptive architecture changes or major framework releases detected today. Your stack remains stable."

    @classmethod
    def answer_mtech_query(cls, query: str) -> str:
        """Answers queries on MTech learning radar, arXiv papers, and model architectures."""
        stories = cls.get_mtech_intelligence(limit=3)
        if stories:
            lines = ["📚 MTech / Learning Radar (arXiv NLP & Model Architectures):"]
            for s in stories:
                summary = s.get("summary", "")[:180] + "..." if len(s.get("summary", "")) > 180 else s.get("summary", "")
                lines.append(f"• {s['title']} ({s['primary_source']})\n  Focus: {summary}")
            return "\n\n".join(lines)
        return "📚 MTech / Learning Radar: No foundational paper breakthroughs flagged in the last 24 hours. Good day for core coursework and execution."

    @classmethod
    def answer_query(cls, query: str) -> str:
        """Answers queries about AI, models, frameworks, and tech."""
        q_lower = query.lower()

        # If asking about specific lab or topic (e.g. OpenAI, DeepSeek, Claude)
        entities = ["openai", "anthropic", "claude", "meta", "llama", "deepseek", "nvidia", "qwen", "google", "gemini"]
        target_entity = next((e for e in entities if e in q_lower), None)

        if target_entity:
            # Query web search and feeds for this specific entity
            search_items = WebSearchTool.search(f"{target_entity} AI latest developments today", max_results=3)
            if search_items:
                snippets = [f"• {r.get('title')}: {r.get('snippet')}" for r in search_items if r.get('snippet')]
                return f"Latest intelligence on {target_entity.capitalize()}:\n" + "\n".join(snippets[:3])

        # General "What's happening in AI today?"
        stories = cls.get_latest_ai_intelligence(limit=3)
        if stories:
            response_lines = ["Here are the key AI and Tech developments today:"]
            for s in stories:
                why = s.get("why_it_matters") or "Signals key evolution in AI capability or tooling."
                response_lines.append(f"• {s['title']} ({s['primary_source']})\n  Impact: {why}")
            return "\n".join(response_lines)

        # Fallback to web search
        web_res = WebSearchTool.search(query, max_results=3)
        if web_res:
            return f"Retrieved intelligence:\n" + "\n".join([f"• {r['title']}: {r.get('snippet', '')}" for r in web_res[:3]])

        return "No breaking AI anomalies or announcements detected at this moment."

