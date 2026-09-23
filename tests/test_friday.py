"""
FRIDAY 2.0 - Comprehensive Test Suite
Validates tools, relevance engine, difference engine, agents, and orchestrator.
"""

import sys
import unittest
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from friday.memory.db import init_db
from friday.memory.profile import UserProfile
from friday.memory.state import SystemStateManager
from friday.tools.weather import WeatherTool
from friday.tools.market import MarketTool
from friday.tools.news_feeds import NewsFeedTool
from friday.relevance.deduplicator import StoryDeduplicator
from friday.relevance.ranker import RelevanceRanker
from friday.agents.orchestrator import AgentOrchestrator
from friday.agents.weather_agent import WeatherAgent
from friday.agents.market_agent import MarketAgent
from friday.agents.ai_tech_agent import AITechAgent
from friday.agents.research_agent import ResearchAgent
from friday.synthesis.synthesizer import BriefingSynthesizer
from friday.synthesis.difference_engine import DifferenceEngine

class TestFridaySystem(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()

    def test_01_user_profile(self):
        profile = UserProfile.get_profile()
        self.assertEqual(profile["name"], "Keertivaas")
        self.assertIn("Artificial Intelligence", profile["interests"])
        self.assertIn("india", profile["watchlists"])
        print("[OK] User profile validated.")

    def test_02_weather_tool(self):
        weather = WeatherTool.get_weather()
        self.assertTrue(weather["available"])
        self.assertIn("Chennai", weather["location"])
        self.assertGreater(weather["temperature"], -10)
        self.assertIn("advisory", weather)
        print(f"[OK] Weather Tool verified: {weather['condition']}, {weather['temperature']} C")

    def test_03_market_tool(self):
        overview = MarketTool.get_market_overview()
        self.assertTrue(len(overview["india"]) > 0)
        self.assertTrue(len(overview["us"]) > 0)
        self.assertIn("commodities", overview)
        self.assertTrue(len(overview["commodities"]) >= 2)
        comm_syms = [c["symbol"] for c in overview["commodities"]]
        self.assertIn("GC=F", comm_syms)
        self.assertIn("SI=F", comm_syms)
        print(f"[OK] Market Tool verified: Gold & Silver tracked. Summary: {overview['summary']}")

    def test_03b_schedule_config(self):
        from friday.config import MORNING_BRIEF_TIME, EVENING_BRIEF_TIME
        self.assertEqual(MORNING_BRIEF_TIME, "10:00")
        self.assertEqual(EVENING_BRIEF_TIME, "19:00")
        print(f"[OK] Schedule verified: Morning @ {MORNING_BRIEF_TIME} IST, Evening @ {EVENING_BRIEF_TIME} IST.")

    def test_04_deduplication(self):
        sample_articles = [
            {"id": "1", "title": "Google DeepMind unveils new Gemini model update", "url": "http://a.com", "source": "Source A", "category": "ai", "summary": "Short snippet"},
            {"id": "2", "title": "Google DeepMind unveils new Gemini model with speed boost", "url": "http://b.com", "source": "Source B", "category": "ai", "summary": "Longer informative summary with extra details"},
            {"id": "3", "title": "RBI keeps repo rate unchanged at 6.5 percent", "url": "http://c.com", "source": "Source C", "category": "india", "summary": "RBI rate news"}
        ]
        deduped = StoryDeduplicator.deduplicate(sample_articles, threshold=0.35)
        # First two should merge
        self.assertEqual(len(deduped), 2)
        ai_story = next(s for s in deduped if s["category"] == "ai")
        self.assertTrue(ai_story["is_cross_verified"])
        self.assertEqual(ai_story["source_count"], 2)
        print(f"[OK] Deduplication verified: {len(sample_articles)} -> {len(deduped)} merged stories.")

    def test_05_relevance_ranker(self):
        sample_stories = [
            {"id": "1", "title": "Celebrity spotted at movie premiere", "summary": "Gossip", "category": "news"},
            {"id": "2", "title": "NVIDIA launches new open-weight AI agent architecture", "summary": "Breakthrough in AI chips and reasoning", "category": "ai"},
            {"id": "3", "title": "Chennai Metro expansion approved by Tamil Nadu cabinet", "summary": "Urban transit infrastructure upgrade", "category": "tamil_nadu"},
            {"id": "4", "title": "React 19 Server Components deep dive", "summary": "Frontend architecture optimizations", "category": "engineering"},
            {"id": "5", "title": "Attention Is Not All You Need: arXiv preprint", "summary": "NLP model architecture study", "category": "mtech"}
        ]
        grouped = RelevanceRanker.rank_and_group(sample_stories)
        self.assertIsNotNone(grouped["one_thing_to_know"])
        self.assertTrue(len(grouped["sections"]) > 0)
        print(f"[OK] Relevance Ranker verified: One Thing You Should Know selected: '{grouped['one_thing_to_know']['title']}'. Dynamic sections: {list(grouped['sections'].keys())}")

    def test_06_orchestrator_queries(self):
        # Weather query
        res_w = AgentOrchestrator.process_query("What is the weather and commute in Chennai today?")
        self.assertEqual(res_w["intent"], "weather")
        self.assertIn("Chennai", res_w["response"])

        # Market query (Gold & Silver)
        res_m = AgentOrchestrator.process_query("What is the gold and silver price today?")
        self.assertEqual(res_m["intent"], "market")
        self.assertIn("Gold", res_m["response"])

        # Engineering radar
        res_eng = AgentOrchestrator.process_query("Check engineering radar for React and frontend")
        self.assertEqual(res_eng["intent"], "engineering")
        self.assertIn("Engineering Radar", res_eng["response"])

        # MTech radar
        res_mtech = AgentOrchestrator.process_query("Any updates on mtech learning radar and arxiv papers?")
        self.assertEqual(res_mtech["intent"], "mtech")
        self.assertIn("MTech", res_mtech["response"])

        # One thing to know
        res_one = AgentOrchestrator.process_query("What is the one thing to know today?")
        self.assertEqual(res_one["intent"], "one_thing")
        self.assertIn("ONE THING YOU SHOULD KNOW", res_one["response"])

        print("[OK] Orchestrator intent routing verified for Weather, Markets (Gold/Silver), Engineering, MTech, and One Thing.")

    def test_07_morning_brief_pipeline(self):
        brief = AgentOrchestrator.run_morning_brief()
        self.assertEqual(brief["type"], "morning")
        self.assertTrue(len(brief["stories"]) > 0)
        self.assertIn("html_content", brief)
        self.assertIn("summary", brief)

        # Check DB persistence
        saved = SystemStateManager.get_briefing(brief["id"])
        self.assertIsNotNone(saved)
        self.assertEqual(saved["id"], brief["id"])
        print(f"[OK] Morning Briefing Pipeline verified: {brief['id']} created with {len(brief['stories'])} stories.")

    def test_08_evening_diff_brief_pipeline(self):
        brief = AgentOrchestrator.run_evening_brief()
        self.assertEqual(brief["type"], "evening")
        self.assertIn("diff", brief)
        self.assertIn("summary", brief)
        self.assertIn("html_content", brief)

        saved = SystemStateManager.get_briefing(brief["id"])
        self.assertIsNotNone(saved)
        self.assertEqual(saved["id"], brief["id"])
        print(f"[OK] Evening Difference Briefing Pipeline verified: {brief['id']} created with diff detection.")

if __name__ == "__main__":
    unittest.main()
