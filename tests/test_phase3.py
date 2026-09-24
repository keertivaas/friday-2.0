"""
FRIDAY 2.0 - Phase 3 & 3-Model Voting Committee Test Suite
Validates:
  1. Mixture-of-Judges 3-Model Voting Committee (Borda Count & Consensus)
  2. Semantic Cross-Encoder Profile Reranker
  3. Pydantic Guided Decoding & Structured Schemas
  4. Agentic Critic / Reflector Loop with Self-Correction
  5. Neural Audio Podcast Generation (Edge-TTS)
  6. Telegram Bot Command Router
"""

import sys
import os
import unittest
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from friday.memory.db import init_db
from friday.relevance.voting import TopicVotingCommittee
from friday.relevance.ranker import RelevanceRanker
from friday.synthesis.schemas import (
    HeroStorySchema, BriefingItemSchema, CriticEvaluationSchema, ExecutiveBriefingSchema
)
from friday.synthesis.synthesizer import BriefingSynthesizer
from friday.outputs.audio import AudioBriefingEngine
from friday.bot.telegram_bot import TelegramBot

class TestPhase3AndVoting(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()

    def test_01_topic_voting_committee(self):
        """Verifies 3-Model Committee evaluates across Tech, Macro, and Pragmatic perspectives."""
        candidate_stories = [
            {
                "id": "story_ai",
                "title": "DeepSeek unveils V3 open-weight reasoning model matching frontier performance",
                "summary": "Novel architectural breakthrough with SWE-bench benchmark validation and open weights.",
                "category": "ai",
                "url": "https://example.com/ai"
            },
            {
                "id": "story_macro",
                "title": "RBI holds repo rate steady; NIFTY 50 and Gold reach new quarterly highs",
                "summary": "Monetary policy committee maintains liquidity amid global inflation concerns.",
                "category": "india",
                "url": "https://example.com/macro"
            },
            {
                "id": "story_trivial",
                "title": "Local municipal pond beautification and flower show inaugurated in Chennai",
                "summary": "Annual heritage walk and sapling plantation completed at neighborhood park.",
                "category": "tamil_nadu",
                "url": "https://example.com/park"
            }
        ]

        result = TopicVotingCommittee.vote_and_rank(candidate_stories, top_k=3)
        hero = result["hero_story"]
        verdict = result["committee_verdict"]

        self.assertIsNotNone(hero)
        self.assertIn("DeepSeek", hero["title"])
        self.assertIn("Consensus Winner", verdict)

        # Tech score should be high for DeepSeek
        scores = hero["voting"]["scores"]
        self.assertGreaterEqual(scores["tech"], 8.0)

        # Trivial story should have low pragmatic score due to anti-triviality penalty
        trivial_eval = next(c for c in result["ranked_candidates"] if c["id"] == "story_trivial")
        self.assertLess(trivial_eval["voting"]["scores"]["pragmatic"], 5.0)

        print(f"[OK] 3-Model Committee verified: {verdict}")

    def test_02_semantic_cross_encoder_reranker(self):
        """Verifies semantic profile alignment scoring."""
        profile = {
            "name": "Keertivaas",
            "interests": ["Artificial Intelligence", "Frontend Architecture", "MTech Research"],
            "location": "Chennai, Tamil Nadu"
        }

        s_tech = {
            "title": "React 19 Server Components and compiler architecture optimizations",
            "summary": "Distributed frontend performance and concurrency improvements.",
            "category": "engineering"
        }
        s_generic = {
            "title": "Random generic news about cinema award ceremony",
            "summary": "Actors attend annual celebration.",
            "category": "news"
        }

        score_tech = RelevanceRanker._compute_semantic_score(s_tech, profile)
        score_generic = RelevanceRanker._compute_semantic_score(s_generic, profile)

        self.assertGreater(score_tech, score_generic)
        self.assertGreaterEqual(score_tech, 3.0)
        self.assertEqual(score_generic, 0.0)

        print(f"[OK] Semantic Reranker verified: Tech score {score_tech} vs Generic {score_generic}")

    def test_03_guided_decoding_schemas(self):
        """Verifies strict schema validation with Pydantic."""
        hero = HeroStorySchema(
            title="Open-Weight Frontier LLM Released",
            why_it_matters="Reduces proprietary model dependence.",
            category="ai",
            consensus_score=9.4,
            committee_verdict="Consensus Winner: Tech (9.6) | Macro (8.8) | Pragmatic (9.0)"
        )
        self.assertEqual(hero.consensus_score, 9.4)
        self.assertIn("Tech", hero.committee_verdict)

        critic = CriticEvaluationSchema(
            is_approved=True,
            score=9.5,
            critique="Passed all checks.",
            anti_triviality_passed=True
        )
        self.assertTrue(critic.is_approved)
        print("[OK] Pydantic Guided Decoding Schemas validated.")

    def test_04_agentic_critic_reflection_and_self_correction(self):
        """Verifies Critic flags trivial topics and automatically auto-corrects them."""
        flawed_briefing = {
            "one_thing_to_know": {
                "title": "Flower show and pond cleaning drive inaugurated at city park",
                "summary": "Heritage walk and saplings planted.",
                "why_it_matters": "Local park update"
            },
            "weather": {"condition": "Overcast", "advisory": "Minimal commute impact."},
            "sections": {
                "ai": [
                    {
                        "title": "Anthropic reveals frontier safety research benchmark",
                        "summary": "New evaluation metrics for AI alignment.",
                        "why_it_matters": "Frontier AI safety milestone."
                    }
                ]
            }
        }

        critic_result = BriefingSynthesizer.run_agentic_critic(flawed_briefing)
        self.assertFalse(critic_result["is_approved"])
        self.assertTrue(len(critic_result["suggested_edits"]) > 0)
        # Self-correction: the trivial hero should have been replaced with the AI candidate!
        self.assertIn("Anthropic", flawed_briefing["one_thing_to_know"]["title"])
        print(f"[OK] Agentic Critic verified: Self-corrected trivial item -> '{flawed_briefing['one_thing_to_know']['title']}'.")

    def test_05_audio_podcast_engine(self):
        """Verifies Edge-TTS podcast generation and MP3 output."""
        sample_brief = {
            "id": "test_audio_brief",
            "type": "morning",
            "summary": "10:00 IST Brief: Frontier AI model update and steady markets.",
            "weather": {"available": True, "condition": "Overcast", "temperature": 32, "advisory": "Commute is clear."},
            "market": {"summary": "NIFTY 50 steady; Gold and Silver firm."},
            "one_thing_to_know": {
                "title": "DeepSeek-V3 Open Weights Release",
                "why_it_matters": "Major breakthrough for open source AI."
            },
            "sections": {
                "ai": [{"title": "Agentic Reasoning in Production", "why_it_matters": "Engineering impact"}]
            }
        }

        script = AudioBriefingEngine.generate_podcast_script(sample_brief)
        self.assertIn("Good morning Keertivaas", script)
        self.assertIn("DeepSeek-V3", script)
        self.assertIn("In Chennai", script)

        audio_path = AudioBriefingEngine.generate_briefing_audio(sample_brief, custom_filename="test_brief_phase3.mp3")
        self.assertIsNotNone(audio_path)
        self.assertTrue(os.path.exists(audio_path))
        self.assertGreater(os.path.getsize(audio_path), 5000)
        print(f"[OK] Audio Briefing Engine verified: MP3 generated at {audio_path} ({os.path.getsize(audio_path)} bytes).")

    def test_06_telegram_bot_commands(self):
        """Verifies Telegram Bot command dispatcher."""
        bot = TelegramBot(token="mock_token_for_testing_12345")
        self.assertTrue(bot.is_configured())

        help_reply = bot.handle_command("/help", "123456")
        self.assertIn("FRIDAY 2.0", help_reply)
        self.assertIn("/brief", help_reply)

        weather_reply = bot.handle_command("/weather", "123456")
        self.assertIn("Chennai Weather", weather_reply)

        market_reply = bot.handle_command("/market", "123456")
        self.assertIn("Markets & Commodities", market_reply)

        print("[OK] Telegram Bot Command Dispatcher verified.")

if __name__ == "__main__":
    unittest.main()
