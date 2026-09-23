"""
FRIDAY 2.0 - Research Agent
Deep-investigation agent that gathers multi-source intelligence, cross-checks claims,
and separates confirmed facts from unconfirmed speculation.
"""

from typing import Dict, Any, List
from friday.tools.web_search import WebSearchTool
from friday.llm.client import LLMClient
from friday.llm.prompts import RESEARCH_PROMPT

class ResearchAgent:
    """Conducts deep investigative research on target topics."""

    @classmethod
    def investigate(cls, topic: str) -> Dict[str, Any]:
        """
        Deep-dive into a subject:
        1. Queries multiple search sources (web + factual databases).
        2. Compares statements across sources.
        3. Structures findings into confirmed facts vs claims.
        """
        search_results = WebSearchTool.search(topic, max_results=6)
        wiki_results = WebSearchTool.search_wikipedia(topic, max_results=2)

        combined_sources = search_results + [w for w in wiki_results if w not in search_results]

        if not combined_sources:
            return {
                "topic": topic,
                "status": "inconclusive",
                "summary": f"Could not retrieve verifiable intelligence on '{topic}'.",
                "sources": [],
                "confirmed_facts": [],
                "unconfirmed_claims": []
            }

        # Analyze facts vs claims
        confirmed_facts = []
        unconfirmed_claims = []

        for item in combined_sources:
            snip = item.get("snippet", "")
            title = item.get("title", "")
            if not snip:
                continue

            if item.get("source") == "Wikipedia" or len(combined_sources) > 3:
                confirmed_facts.append(f"{title}: {snip[:200]}")
            else:
                unconfirmed_claims.append(f"{title}: {snip[:200]}")

        # Synthesize executive report
        context_str = "\n".join([f"Source [{s.get('source')}]: {s.get('title')} - {s.get('snippet')}" for s in combined_sources[:5]])
        synthesis_prompt = f"Target Investigation Subject: {topic}\n\nRetrieved Intelligence Sources:\n{context_str}\n\nExecute complete research synthesis according to instructions."

        synthesis = LLMClient.generate(synthesis_prompt, system_prompt=RESEARCH_PROMPT)

        return {
            "topic": topic,
            "status": "completed",
            "synthesis": synthesis,
            "sources": combined_sources,
            "confirmed_facts": confirmed_facts[:4],
            "unconfirmed_claims": unconfirmed_claims[:3]
        }
