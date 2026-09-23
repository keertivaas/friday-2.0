"""
FRIDAY 2.0 - News Agent
Specialized agent for World geopolitics, India national, and Tamil Nadu/Chennai developments.
"""

from typing import Dict, Any, List
from friday.tools.news_feeds import NewsFeedTool
from friday.tools.web_search import WebSearchTool
from friday.relevance.deduplicator import StoryDeduplicator
from friday.relevance.ranker import RelevanceRanker

class NewsAgent:
    """Monitors global, national, and regional Tamil Nadu newsfeeds."""

    @staticmethod
    def get_top_news(categories: List[str] = ["world", "india", "tamil_nadu"], limit: int = 6) -> List[Dict[str, Any]]:
        """Pulls and deduplicates top news across target categories."""
        all_items = []
        for cat in categories:
            items = NewsFeedTool.fetch_category(cat, max_items=10)
            all_items.extend(items)

        deduped = StoryDeduplicator.deduplicate(all_items)
        ranked = RelevanceRanker.rank_and_filter(deduped, target_count=limit)
        return ranked

    @classmethod
    def answer_query(cls, query: str) -> str:
        """Answers general news queries."""
        q_lower = query.lower()

        # Categorical routing
        cat_interest = []
        if "tamil nadu" in q_lower or "chennai" in q_lower:
            cat_interest.append("tamil_nadu")
        elif "india" in q_lower:
            cat_interest.append("india")
        elif "world" in q_lower or "geopolitics" in q_lower or "global" in q_lower:
            cat_interest.append("world")
        else:
            cat_interest = ["india", "tamil_nadu", "world"]

        stories = cls.get_top_news(categories=cat_interest, limit=3)
        if stories:
            lines = ["Top verified news:"]
            for s in stories:
                lines.append(f"• {s['title']} ({s['primary_source']})")
                if s.get("is_cross_verified"):
                    lines.append(f"  [Verified across {s.get('source_count')} sources]")
            return "\n".join(lines)

        # Web search fallback
        search_res = WebSearchTool.search(query, max_results=3)
        if search_res:
            return "Current reports:\n" + "\n".join([f"• {r['title']}: {r.get('snippet', '')}" for r in search_res[:3]])

        return "No significant headlines matched your query."
