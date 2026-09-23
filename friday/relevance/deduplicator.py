"""
FRIDAY 2.0 - Story Deduplication Engine
Identifies when multiple outlets cover the same underlying event and merges them.
"""

import re
from typing import List, Dict, Any, Set

class StoryDeduplicator:
    """Groups duplicate or overlapping news articles from multiple sources."""

    STOPWORDS = {
        "a", "an", "the", "in", "on", "at", "to", "for", "of", "and", "or", "is", "are",
        "was", "were", "with", "as", "by", "its", "it", "from", "after", "says", "said",
        "new", "has", "have", "over", "into", "about", "top", "how", "why", "what"
    }

    @classmethod
    def _tokenize(cls, text: str) -> Set[str]:
        words = re.findall(r"\b[a-zA-Z0-9]{3,}\b", text.lower())
        return {w for w in words if w not in cls.STOPWORDS}

    @classmethod
    def similarity(cls, title1: str, title2: str) -> float:
        """Calculates Jaccard token overlap between two article titles."""
        tokens1 = cls._tokenize(title1)
        tokens2 = cls._tokenize(title2)
        if not tokens1 or not tokens2:
            return 0.0
        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)
        return len(intersection) / len(union)

    @classmethod
    def deduplicate(cls, articles: List[Dict[str, Any]], threshold: float = 0.38) -> List[Dict[str, Any]]:
        """
        Deduplicates article stream.
        Articles covering the same event are merged into a unified story entity
        with aggregated sources and cross-verification status.
        """
        if not articles:
            return []

        clusters: List[List[Dict[str, Any]]] = []

        for article in articles:
            matched = False
            for cluster in clusters:
                # Check similarity against cluster centroid (first item)
                rep = cluster[0]
                # If categories differ (except related ones), don't merge
                if article.get("category") != rep.get("category"):
                    continue

                sim = cls.similarity(article["title"], rep["title"])
                if sim >= threshold:
                    cluster.append(article)
                    matched = True
                    break

            if not matched:
                clusters.append([article])

        # Convert clusters into merged story objects
        merged_stories: List[Dict[str, Any]] = []

        for cluster in clusters:
            primary = cluster[0]
            # Collect unique sources
            sources = []
            seen_source_names = set()
            for art in cluster:
                src_name = art.get("source", "Source")
                if src_name not in seen_source_names:
                    sources.append({
                        "name": src_name,
                        "url": art.get("url", ""),
                        "title": art.get("title", "")
                    })
                    seen_source_names.add(src_name)

            # Pick the longest / most informative summary
            best_summary = max((art.get("summary", "") for art in cluster), key=len, default=primary.get("summary", ""))

            merged = {
                "id": primary.get("id", ""),
                "title": primary.get("title", ""),
                "summary": best_summary,
                "category": primary.get("category", "general"),
                "url": primary.get("url", ""),
                "primary_source": primary.get("source", "Unknown"),
                "sources": sources,
                "source_count": len(sources),
                "is_cross_verified": len(sources) > 1,
                "published_at": primary.get("published_at", ""),
                "content_hash": primary.get("content_hash", "")
            }
            merged_stories.append(merged)

        return merged_stories
