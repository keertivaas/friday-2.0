"""
FRIDAY 2.0 - Difference Detection Engine (Evening Briefing)
Compares Morning State with Current Evening State to extract material deltas.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from friday.config import USER_NAME, get_ist_now
from friday.memory.state import SystemStateManager
from friday.relevance.deduplicator import StoryDeduplicator
from friday.synthesis.synthesizer import BriefingSynthesizer

class DifferenceEngine:
    """Computes material deltas between morning state and evening state."""

    @classmethod
    def detect_differences(
        cls,
        morning_brief: Optional[Dict[str, Any]],
        current_market: Dict[str, Any],
        current_weather: Dict[str, Any],
        current_stories: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyzes differences:
        - What new stories emerged that were not in the morning brief?
        - How did the markets close relative to morning/previous levels?
        - What are the evening/tomorrow commute developments?
        """
        morning_hashes = set()
        morning_titles = []
        if morning_brief and "content" in morning_brief:
            m_content = morning_brief["content"]
            for s in m_content.get("stories", []):
                h = s.get("content_hash")
                if h:
                    morning_hashes.add(h)
                if s.get("title"):
                    morning_titles.append(s["title"])

        # 1. Filter for brand new stories
        new_stories = []
        updated_stories = []

        for story in current_stories:
            h = story.get("content_hash")
            title = story.get("title", "")

            # Check if this title is too similar to any morning story
            is_similar = False
            for m_t in morning_titles:
                if StoryDeduplicator.similarity(title, m_t) > 0.40:
                    is_similar = True
                    break

            if h not in morning_hashes and not is_similar:
                new_stories.append(story)
            elif is_similar:
                updated_stories.append(story)

        # 2. Market Delta Summary
        market_notes = []
        for q in current_market.get("india", []):
            if q.get("available") and q.get("symbol") in ("^NSEI", "^BSESN"):
                sign = "+" if q.get("change", 0) >= 0 else ""
                market_notes.append(f"{q['name']} closed at {q['price']} ({sign}{q['pct_change']}%)")

        market_delta_summary = "; ".join(market_notes) if market_notes else "Indian markets closed."

        # 3. Formulate human difference synthesis
        diff_highlights = []
        if new_stories:
            diff_highlights.append(f"{len(new_stories)} major new developments emerged since the previous briefing.")
        if market_delta_summary:
            diff_highlights.append(f"Market close: {market_delta_summary}.")
        if current_weather.get("advisory"):
            diff_highlights.append(f"Tonight's Chennai advisory: {current_weather['advisory']}")

        diff_summary = " ".join(diff_highlights)

        return {
            "summary": diff_summary,
            "new_stories": new_stories,
            "updated_stories": updated_stories,
            "market_closing": market_delta_summary,
            "new_count": len(new_stories)
        }

    @classmethod
    def synthesize_evening_brief(
        cls,
        current_weather: Dict[str, Any],
        current_market: Dict[str, Any],
        ranked_stories: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Synthesizes the Evening Briefing emphasizing difference detection."""
        from friday.llm.client import LLMClient
        LLMClient.reset_run_telemetry()

        date_str = get_ist_now().strftime("%Y-%m-%d")
        briefing_id = f"evening_{date_str}"

        # Get last morning briefing
        morning_brief = SystemStateManager.get_last_briefing("morning")

        # Detect deltas
        diff_data = cls.detect_differences(morning_brief, current_market, current_weather, ranked_stories)

        # Prioritize new stories over repeat ones, ensuring full candidate pool across categories
        stories_to_include = list(diff_data.get("new_stories", []))
        for s in ranked_stories:
            if s not in stories_to_include:
                stories_to_include.append(s)

        # Enrich market narrative with ingested story headlines if needed
        if stories_to_include and not current_market.get("corporate_triggers"):
            from friday.tools.market import CausalAttributionEngine
            headlines = [s.get("title", "") for s in stories_to_include]
            causal_res = CausalAttributionEngine.attribute(
                commodities=current_market.get("commodities", []),
                india_quotes=current_market.get("india", []),
                us_quotes=current_market.get("us", []),
                news_headlines=headlines
            )
            current_market["narrative"] = causal_res.get("narrative", current_market.get("narrative", ""))
            current_market["summary"] = current_market["narrative"]
            current_market["corporate_triggers"] = causal_res.get("corporate_triggers", [])
            current_market["causal_breakdown"] = causal_res.get("causal_breakdown", [])

        # Group stories into dynamic sections and select "One Thing To Know"
        from friday.relevance.ranker import RelevanceRanker
        grouped = RelevanceRanker.rank_and_group(stories_to_include)
        one_thing = grouped.get("one_thing_to_know")
        sections = grouped.get("sections", {})

        # Ensure story-specific "why_it_matters" takeaways (batched LLM call + deterministic fallback)
        BriefingSynthesizer.enrich_batch_why_it_matters(one_thing, sections)

        briefing_data = {
            "id": briefing_id,
            "type": "evening",
            "title": f"Evening Executive Brief (Intraday Diff) — {get_ist_now().strftime('%d %b %Y')}",
            "summary": diff_data["summary"],
            "weather": current_weather,
            "market": current_market,
            "diff": diff_data,
            "one_thing_to_know": one_thing,
            "sections": sections,
            "stories": stories_to_include,
            "timestamp": get_ist_now().isoformat()
        }

        # Run Agentic Critic inspection & self-reflection on evening diff too
        briefing_data["critic_evaluation"] = BriefingSynthesizer.run_agentic_critic(briefing_data)

        # Render HTML
        briefing_data["html_content"] = BriefingSynthesizer.format_html_briefing(briefing_data)
        briefing_data["llm_engine"] = LLMClient.get_run_brain_label()

        return briefing_data
