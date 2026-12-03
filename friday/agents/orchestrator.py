"""
FRIDAY 2.0 - Agent Orchestrator
Master coordinator: Intent Detection -> Execution Planning -> Agent Dispatch -> Synthesis.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from friday.config import USER_NAME, get_ist_now
from friday.agents.weather_agent import WeatherAgent
from friday.agents.market_agent import MarketAgent
from friday.agents.ai_tech_agent import AITechAgent
from friday.agents.news_agent import NewsAgent
from friday.agents.research_agent import ResearchAgent
from friday.tools.news_feeds import NewsFeedTool
from friday.relevance.deduplicator import StoryDeduplicator
from friday.relevance.ranker import RelevanceRanker
from friday.synthesis.synthesizer import BriefingSynthesizer
from friday.synthesis.difference_engine import DifferenceEngine
from friday.memory.state import SystemStateManager
from friday.llm.client import LLMClient

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """The central brain orchestrating intent classification, agents, and scheduled jobs."""

    @classmethod
    def classify_intent(cls, query: str) -> str:
        """Classifies incoming user intent into domain routing."""
        q = query.lower().strip()

        # Morning Brief triggers
        if any(w in q for w in ["morning brief", "run morning", "trigger morning", "start morning"]):
            return "morning_job"

        # Evening Brief triggers
        if any(w in q for w in ["evening brief", "run evening", "trigger evening", "start evening", "diff brief"]):
            return "evening_job"

        # One Thing You Should Know trigger
        if any(w in q for w in ["one thing", "one thing to know", "most important thing", "single thing"]):
            return "one_thing"

        # Engineering Radar triggers
        if any(w in q for w in ["engineering radar", "react", "frontend", "typescript", "career radar"]):
            return "engineering"

        # MTech / Research Radar triggers
        if any(w in q for w in ["mtech", "arxiv", "nlp research", "paper", "learning radar"]):
            return "mtech"

        # Deep Research triggers
        if any(w in q for w in ["investigate", "deep dive", "research properly", "research", "analyze company"]):
            return "research"

        # Weather / Commute triggers
        if any(w in q for w in ["weather", "rain", "umbrella", "temperature", "forecast", "commute in chennai"]):
            return "weather"

        # Market / Finance triggers (including Gold & Silver)
        if any(w in q for w in ["market", "nifty", "sensex", "gold", "silver", "commodity", "stock", "share price", "nasdaq", "s&p", "nvidia", "tcs", "invest"]):
            return "market"

        # AI / Tech triggers
        if any(w in q for w in ["ai", "llm", "deepseek", "claude", "gpt", "openai", "anthropic", "meta", "open-source model", "transformer"]):
            return "ai_tech"

        # News / Geopolitics triggers
        if any(w in q for w in ["news", "headline", "tamil nadu", "chennai", "india", "world", "politics"]):
            return "news"

        return "general"

    @classmethod
    def process_query(cls, query: str) -> Dict[str, Any]:
        """Processes an interactive user query through the agent mesh."""
        intent = cls.classify_intent(query)
        logger.info(f"Classified query '{query}' as intent: {intent}")

        if intent == "weather":
            response_text = WeatherAgent.answer_query(query)
            return {
                "intent": intent,
                "agent": "WeatherAgent",
                "response": response_text,
                "speech_text": response_text
            }

        elif intent == "market":
            response_text = MarketAgent.answer_query(query)
            return {
                "intent": intent,
                "agent": "MarketAgent",
                "response": response_text,
                "speech_text": response_text
            }

        elif intent == "ai_tech":
            response_text = AITechAgent.answer_query(query)
            return {
                "intent": intent,
                "agent": "AITechAgent",
                "response": response_text,
                "speech_text": response_text
            }

        elif intent == "news":
            response_text = NewsAgent.answer_query(query)
            return {
                "intent": intent,
                "agent": "NewsAgent",
                "response": response_text,
                "speech_text": response_text
            }

        elif intent == "one_thing":
            cat_feeds = NewsFeedTool.fetch_all_categories()
            all_articles = [item for items in cat_feeds.values() for item in items]
            deduped = StoryDeduplicator.deduplicate(all_articles)
            grouped = RelevanceRanker.rank_and_group(deduped)
            hero = grouped.get("one_thing_to_know")
            if hero:
                why = hero.get("why_it_matters") or BriefingSynthesizer.generate_why_it_matters(hero)
                resp = f"⭐ ONE THING YOU SHOULD KNOW TODAY:\n\n**{hero.get('title')}**\nSource: {hero.get('primary_source')}\n\n💡 Why it matters to you:\n{why}"
            else:
                resp = "⭐ ONE THING YOU SHOULD KNOW TODAY:\nAll primary systems and markets are operating steadily without high-impact anomalies."
            return {
                "intent": intent,
                "agent": "Orchestrator",
                "response": resp,
                "speech_text": resp
            }

        elif intent == "engineering":
            response_text = AITechAgent.answer_engineering_query(query)
            return {
                "intent": intent,
                "agent": "AITechAgent",
                "response": response_text,
                "speech_text": response_text
            }

        elif intent == "mtech":
            response_text = AITechAgent.answer_mtech_query(query)
            return {
                "intent": intent,
                "agent": "AITechAgent",
                "response": response_text,
                "speech_text": response_text
            }

        elif intent == "research":
            # Extract topic
            topic = query
            for prefix in ["investigate", "deep dive into", "research properly", "research", "friday"]:
                if topic.lower().startswith(prefix):
                    topic = topic[len(prefix):].strip()
            result = ResearchAgent.investigate(topic or query)
            return {
                "intent": intent,
                "agent": "ResearchAgent",
                "response": result.get("synthesis", "Research complete."),
                "details": result,
                "speech_text": f"Research complete on {topic}. Key findings have been compiled."
            }

        elif intent == "morning_job":
            brief = cls.run_morning_brief()
            return {
                "intent": intent,
                "agent": "Orchestrator",
                "response": f"Morning brief generated successfully. Summary: {brief['summary']}",
                "briefing_id": brief["id"],
                "speech_text": f"Morning brief generated, Keertivaas. {brief['summary']}"
            }

        elif intent == "evening_job":
            brief = cls.run_evening_brief()
            return {
                "intent": intent,
                "agent": "Orchestrator",
                "response": f"Evening difference brief generated successfully. Summary: {brief['summary']}",
                "briefing_id": brief["id"],
                "speech_text": f"Evening brief generated, Keertivaas. {brief['summary']}"
            }

        else:
            # General conversation handled by LLM with FRIDAY persona
            prompt = f"User Keertivaas says: {query}\n\nRespond concisely and sharply as FRIDAY."
            ans = LLMClient.generate(prompt)
            return {
                "intent": "general",
                "agent": "FRIDAY Core",
                "response": ans,
                "speech_text": ans
            }

    @classmethod
    def run_morning_brief(cls) -> Dict[str, Any]:
        """
        Executes the 09:00 IST Morning Briefing:
        1. Telemetry: Chennai weather + Indian & US market overview
        2. Ingestion: RSS feeds across all categories
        3. Processing: Deduplication + Multi-signal ranking
        4. Synthesis: Fact extraction, 'Why it matters'
        5. Storage & Dispatch: SQLite + Email outbox
        """
        job_id = SystemStateManager.record_job("morning_brief", "running", "Initiating Morning Executive Brief")
        try:
            weather = WeatherAgent.get_current_conditions()
            market = MarketAgent.get_overview(use_llm=False)

            # Ingest all category feeds
            cat_feeds = NewsFeedTool.fetch_all_categories()
            all_articles = []
            for cat, items in cat_feeds.items():
                all_articles.extend(items)

            # Deduplicate
            deduped = StoryDeduplicator.deduplicate(all_articles)

            # Synthesize across all deduplicated candidate stories
            brief = BriefingSynthesizer.synthesize_morning_brief(weather, market, deduped)

            # Generate Neural Voice Briefing Podcast (Edge-TTS)
            audio_path = None
            try:
                from friday.outputs.audio import AudioBriefingEngine
                audio_path = AudioBriefingEngine.generate_briefing_audio(brief)
                if audio_path:
                    brief["audio_path"] = audio_path
            except Exception as e:
                logger.warning(f"Audio briefing synthesis skipped: {e}")

            # Lazy import email service to prevent circular dependencies
            from friday.outputs.email_service import EmailService
            email_status = EmailService.send_briefing(brief, audio_path=audio_path)

            # Save in database
            SystemStateManager.save_briefing(
                briefing_id=brief["id"],
                b_type="morning",
                title=brief["title"],
                summary=brief["summary"],
                content=brief,
                html_content=brief.get("html_content", ""),
                status="completed"
            )

            SystemStateManager.record_job("morning_brief", "success", f"Briefing {brief['id']} created. Email sent: {email_status}")
            return brief

        except Exception as e:
            logger.error(f"Morning brief execution failed: {e}", exc_info=True)
            SystemStateManager.record_job("morning_brief", "failed", error=str(e))
            raise

    @classmethod
    def run_evening_brief(cls) -> Dict[str, Any]:
        """
        Executes the 19:00 IST Evening Briefing:
        1. Telemetry: Evening weather + Market closing
        2. Ingestion: Afternoon & breaking news
        3. Difference Engine: Detects deltas from morning state
        4. Synthesis: Highlights what materially changed
        5. Storage & Dispatch: SQLite + Email outbox
        """
        job_id = SystemStateManager.record_job("evening_brief", "running", "Initiating Evening Executive Brief")
        try:
            weather = WeatherAgent.get_current_conditions()
            market = MarketAgent.get_overview(use_llm=False)

            cat_feeds = NewsFeedTool.fetch_all_categories()
            all_articles = []
            for cat, items in cat_feeds.items():
                all_articles.extend(items)

            deduped = StoryDeduplicator.deduplicate(all_articles)

            brief = DifferenceEngine.synthesize_evening_brief(weather, market, deduped)

            # Generate Neural Voice Briefing Podcast (Edge-TTS)
            audio_path = None
            try:
                from friday.outputs.audio import AudioBriefingEngine
                audio_path = AudioBriefingEngine.generate_briefing_audio(brief)
                if audio_path:
                    brief["audio_path"] = audio_path
            except Exception as e:
                logger.warning(f"Audio briefing synthesis skipped: {e}")

            from friday.outputs.email_service import EmailService
            email_status = EmailService.send_briefing(brief, audio_path=audio_path)

            SystemStateManager.save_briefing(
                briefing_id=brief["id"],
                b_type="evening",
                title=brief["title"],
                summary=brief["summary"],
                content=brief,
                html_content=brief.get("html_content", ""),
                status="completed"
            )

            SystemStateManager.record_job("evening_brief", "success", f"Briefing {brief['id']} created. Email sent: {email_status}")
            return brief

        except Exception as e:
            logger.error(f"Evening brief execution failed: {e}", exc_info=True)
            SystemStateManager.record_job("evening_brief", "failed", error=str(e))
            raise
