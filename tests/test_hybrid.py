"""
FRIDAY 2.0 - Dense + Sparse Hybrid Engine Test Suite
Tests:
  1. Dense + Sparse Two-Key Handshake (No SaaS false positive on German Court paper)
  2. Dense + Sparse Hybrid Deduplication (Cross-vocabulary merging)
  3. Hybrid Hero Card Selection (Landmark AI vs Niche Paper vs Civic Fluff)
  4. Sub-millisecond CPU Vector Performance
"""

import sys
import unittest
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from friday.relevance.embeddings import SemanticVectorEngine
from friday.relevance.deduplicator import StoryDeduplicator
from friday.relevance.voting import TopicVotingCommittee
from friday.relevance.ranker import RelevanceRanker
from friday.synthesis.synthesizer import BriefingSynthesizer

class TestDenseSparseHybridEngine(unittest.TestCase):

    def test_01_two_key_handshake_saas_vs_academic_nlp(self):
        """Verifies that the German Court paper is never tagged as SaaS and correctly gets academic takeaway."""
        german_court_story = {
            "title": "Classifying Interpretive Canons at the Sentence Level: A Benchmark from the German Federal Constitutional Court",
            "summary": "Judicial reasoning remains challenging for large language models (LLMs) to analyze. This paper contributes a sentence-level benchmark for evaluating the ability of LLMs to classify interpretive canons as articulated by Larenz in the tradition of Savigny. Our contributions are threefold.",
            "category": "mtech"
        }

        # 1. Semantic Vector Engine check
        saas_affinity = SemanticVectorEngine.get_domain_affinity(
            f"{german_court_story['title']} {german_court_story['summary']}", "b2b_saas"
        )
        nlp_affinity = SemanticVectorEngine.get_domain_affinity(
            f"{german_court_story['title']} {german_court_story['summary']}", "academic_nlp"
        )

        self.assertEqual(saas_affinity, 0.0)
        self.assertGreater(nlp_affinity, 0.15)

        # 2. Synthesizer takeaway check
        takeaway = BriefingSynthesizer.generate_why_it_matters(german_court_story)
        self.assertNotIn("SaaS", takeaway)
        self.assertNotIn("enterprise software", takeaway.lower())
        self.assertIn("academic research", takeaway.lower())

        # 3. Legitimate SaaS story should still get SaaS takeaway
        zoho_story = {
            "title": "Zoho announces new cloud ERP and CRM platform for Indian enterprises",
            "summary": "Expanding enterprise software suite for B2B supply chain operations.",
            "category": "tamil_nadu"
        }
        zoho_takeaway = BriefingSynthesizer.generate_why_it_matters(zoho_story)
        self.assertIn("SaaS", zoho_takeaway)

        print("[OK] Two-Key Handshake validated: German Court paper -> Academic NLP; Zoho -> B2B SaaS.")

    def test_02_hybrid_deduplication(self):
        """Verifies hybrid deduplication merges paraphrased reports with matching entities."""
        story_a = {
            "id": "1",
            "title": "RBI monetary policy committee keeps repo rate unchanged at 6.5%",
            "summary": "Governor announces policy pause amid stable macroeconomic indicators.",
            "source": "The Hindu",
            "category": "india"
        }
        story_b = {
            "id": "2",
            "title": "India central bank pauses interest rate hikes holding repo rate at 6.5 percent",
            "summary": "Monetary authorities maintain key borrowing benchmark.",
            "source": "Reuters",
            "category": "india"
        }

        sim = StoryDeduplicator.similarity(story_a["title"], story_b["title"])
        self.assertGreaterEqual(sim, 0.35)

        deduped = StoryDeduplicator.deduplicate([story_a, story_b], threshold=0.35)
        self.assertEqual(len(deduped), 1)
        self.assertTrue(deduped[0]["is_cross_verified"])
        self.assertEqual(deduped[0]["source_count"], 2)

        print(f"[OK] Hybrid Deduplication verified: Merged paraphrased stories with similarity {sim:.3f}.")

    def test_03_hybrid_hero_card_selection(self):
        """Verifies that a landmark frontier release beats a narrow court preprint for the Hero Card."""
        landmark_ai = {
            "id": "frontier_1",
            "title": "DeepSeek releases V3 open-weight reasoning model beating proprietary models on SWE-bench",
            "summary": "Major open-source weights release with full architecture weights and evaluation logs.",
            "category": "ai"
        }
        narrow_court_paper = {
            "id": "paper_2",
            "title": "Classifying Interpretive Canons at the Sentence Level: A Benchmark from the German Federal Constitutional Court",
            "summary": "Judicial reasoning benchmark for evaluating interpretive canons in German court decisions.",
            "category": "mtech"
        }
        routine_park = {
            "id": "civic_3",
            "title": "Local municipal park pond beautification and flower show completed",
            "summary": "Neighborhood sapling plantation and annual heritage walk.",
            "category": "tamil_nadu"
        }

        grouped = RelevanceRanker.rank_and_group([landmark_ai, narrow_court_paper, routine_park])
        hero = grouped["one_thing_to_know"]

        self.assertIsNotNone(hero)
        self.assertEqual(hero["id"], "frontier_1")
        self.assertIn("DeepSeek", hero["title"])

        # Narrow paper should NOT be the Hero Card, but must be in MTech section
        self.assertNotEqual(hero["id"], "paper_2")
        self.assertIn("mtech", grouped["sections"])
        mtech_titles = [s["title"] for s in grouped["sections"]["mtech"]]
        self.assertTrue(any("German Federal Constitutional Court" in t for t in mtech_titles))

        print(f"[OK] Hybrid Hero Selection verified: Winner = '{hero['title']}'. MTech preserves court paper.")

    def test_04_cpu_performance(self):
        """Verifies that vector calculations execute in under 10 milliseconds."""
        import time
        sample_text = "NVIDIA unveils Blackwell architecture GPU for frontier LLM inference and distributed training clusters."
        start = time.perf_counter()
        for _ in range(50):
            SemanticVectorEngine.get_domain_affinity(sample_text, "frontier_ai")
        elapsed_ms = (time.perf_counter() - start) * 1000 / 50

        self.assertLess(elapsed_ms, 5.0)
        print(f"[OK] CPU Vector Performance verified: {elapsed_ms:.3f} ms per evaluation on CPU.")

if __name__ == "__main__":
    unittest.main()
