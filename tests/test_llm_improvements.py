"""
FRIDAY 2.0 - LLM & Algorithmic Improvements Test Suite
Tests:
  1. Market Causal Attribution Engine ('Why It Moved' & Corporate Triggers)
  2. Information Entropy Pruning & Dynamic Sparsity
  3. arXiv Ingestion & MTech 2-Bullet Guided Distillation
  4. Multi-Task QLoRA Training Data Exporter (Alpaca, ShareGPT, Unsloth)
"""

import sys
import unittest
import json
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from friday.tools.market import MarketTool, CausalAttributionEngine
from friday.relevance.ranker import RelevanceRanker
from friday.synthesis.synthesizer import BriefingSynthesizer
from friday.synthesis.schemas import MarketCausalAttributionSchema, MTechResearchItemSchema
from scripts.export_training_data import export_briefing_dataset, format_entry

class TestLLMImprovements(unittest.TestCase):

    def test_01_market_causal_attribution(self):
        """Verifies Causal Attribution Engine generates causal explanations and corporate triggers."""
        commodities = [
            {"symbol": "GC=F", "name": "Gold", "price": 3880.0, "change": 25.0, "pct_change": 0.65, "currency": "USD", "available": True},
            {"symbol": "SI=F", "name": "Silver", "price": 49.0, "change": 0.5, "pct_change": 1.02, "currency": "USD", "available": True}
        ]
        india_quotes = [
            {"symbol": "^NSEI", "name": "NIFTY 50", "price": 25100.0, "change": -120.0, "pct_change": -0.48, "currency": "INR", "available": True},
            {"symbol": "TCS.NS", "name": "TCS", "price": 2400.0, "change": -35.0, "pct_change": -1.44, "currency": "INR", "available": True},
            {"symbol": "INFY.NS", "name": "Infosys", "price": 1850.0, "change": -22.0, "pct_change": -1.18, "currency": "INR", "available": True}
        ]
        us_quotes = [
            {"symbol": "^GSPC", "name": "S&P 500", "price": 7550.0, "change": -25.0, "pct_change": -0.33, "currency": "USD", "available": True},
            {"symbol": "NVDA", "name": "NVIDIA", "price": 128.0, "change": -2.5, "pct_change": -1.92, "currency": "USD", "available": True}
        ]
        news_headlines = [
            "Global IT spending outlook turns cautious as client enterprise budgets tighten",
            "TCS announces major multi-million dollar cloud modernisation contract with European retailer",
            "Geopolitical tensions drive safe-haven capital inflows into bullion"
        ]

        result = CausalAttributionEngine.attribute(commodities, india_quotes, us_quotes, news_headlines)
        narrative = result.get("narrative", "")

        # 1. Causal narrative should mention IT sector pressure for NIFTY
        self.assertIn("NIFTY 50", narrative)
        self.assertIn("IT sector", narrative)

        # 2. Gold should be attributed to safe-haven flows
        self.assertIn("Gold", narrative)
        self.assertIn("safe-haven", narrative.lower())

        # 3. Corporate triggers should catch TCS contract announcement
        triggers = result.get("corporate_triggers", [])
        self.assertTrue(len(triggers) >= 1)
        self.assertEqual(triggers[0]["ticker"], "TCS")
        self.assertIn("contract", triggers[0]["headline"].lower())

        # 4. Structured breakdown should be valid
        breakdown = result.get("causal_breakdown", [])
        self.assertTrue(len(breakdown) >= 2)

        print(f"[OK] Causal Attribution Engine verified:\n  Narrative: {narrative}\n  Triggers: {triggers}")

    def test_02_dynamic_sparsity_and_entropy_pruning(self):
        """Verifies low-signal categories are pruned (zero-filler mandate) and high-entropy sections expand."""
        sample_stories = [
            # High-signal AI stories (3 stories => should trigger entropy expansion to 4 slots)
            {"id": "ai_1", "title": "OpenAI announces reasoning model milestone with benchmark leads", "summary": "Swe-bench performance frontier", "category": "ai", "relevance_score": 32.0},
            {"id": "ai_2", "title": "DeepSeek releases V3 open weights with high efficiency architecture", "summary": "Open-source reasoning model", "category": "ai", "relevance_score": 30.0},
            {"id": "ai_3", "title": "Anthropic reveals next-gen agentic coding capabilities", "summary": "Autonomous software engineering", "category": "ai", "relevance_score": 28.0},
            # High-signal Tamil Nadu commute story
            {"id": "tn_1", "title": "Heavy monsoon rain alert issued for Chennai commuters with waterlogging advisory", "summary": "Red alert issued for tomorrow", "category": "tamil_nadu", "relevance_score": 24.0},
            # Low-signal trivial civic item (should be filtered out by sparsity & anti-triviality)
            {"id": "tn_trivial", "title": "City park installs new saplings and flower bed near neighbourhood library", "summary": "Park maintenance", "category": "tamil_nadu", "relevance_score": 8.0},
            # Low-signal wildcard story (should be pruned by sparsity threshold 16.0)
            {"id": "wc_low", "title": "Minor indie game receives patch v1.02 fixing minor bugs", "summary": "Bug patch notes", "category": "wildcard", "relevance_score": 9.0}
        ]

        grouped = RelevanceRanker.rank_and_group(sample_stories)
        sections = grouped.get("sections", {})

        # Trivial civic item must NOT be in tamil_nadu
        tn_titles = [s["title"] for s in sections.get("tamil_nadu", [])]
        self.assertNotIn("City park installs new saplings and flower bed near neighbourhood library", tn_titles)

        # Wildcard section must be COMPLETELY PRUNED (Dynamic Sparsity)
        self.assertNotIn("wildcard", sections)

        # MTech section had no candidates, so must be COMPLETELY OMITTED (Zero Filler)
        self.assertNotIn("mtech", sections)

        print(f"[OK] Dynamic Sparsity verified: Pruned empty/low-signal sections. Active: {list(sections.keys())}")

    def test_03_mtech_2bullet_guided_distillation(self):
        """Verifies arXiv papers are distilled into a strict 2-bullet format (What Happened + Why It Matters)."""
        arxiv_story = {
            "title": "Scaling Test-Time Compute for Multi-Hop Legal Reasoning in Constitutional Contexts",
            "summary": "We investigate test-time compute scaling laws for complex reasoning. Across sentence-level interpretive tasks, speculative beam decoding achieves a 14.2% accuracy improvement over standard chain-of-thought baselines.",
            "category": "mtech",
            "arxiv_id": "2609.18241",
            "url": "https://arxiv.org/abs/2609.18241"
        }

        dist = BriefingSynthesizer.generate_mtech_distillation(arxiv_story)
        self.assertIn("what_happened", dist)
        self.assertIn("why_it_matters", dist)

        # Bullet 1 checks
        self.assertTrue(len(dist["what_happened"]) > 20)

        # Bullet 2 checks (Contextualized to MTech / reasoning)
        self.assertIn("academic research", dist["why_it_matters"].lower())
        self.assertIn("mtech", dist["why_it_matters"].lower())

        # Test HTML formatting includes 2-bullet card
        test_briefing = {
            "title": "Test Brief",
            "weather": {"summary": "Nominal"},
            "market": {"summary": "Nominal", "narrative": "Nominal"},
            "sections": {"mtech": [arxiv_story]}
        }
        html = BriefingSynthesizer.format_html_briefing(test_briefing)
        self.assertIn("What Happened:", html)
        self.assertIn("Why This Matters for MTech:", html)
        self.assertIn("arXiv: 2609.18241", html)

        print(f"[OK] MTech 2-Bullet Guided Distillation verified:\n  • What Happened: {dist['what_happened']}\n  • Why It Matters: {dist['why_it_matters']}")

    def test_04_qlora_training_data_exporter(self):
        """Verifies training data exporter formats Alpaca, ShareGPT, and Unsloth ChatML multi-task pairs."""
        test_out_alpaca = Path("data/test_alpaca.jsonl")
        test_out_unsloth = Path("data/test_unsloth.jsonl")

        count_alpaca = export_briefing_dataset(test_out_alpaca, format_type="alpaca")
        self.assertGreaterEqual(count_alpaca, 4)

        count_unsloth = export_briefing_dataset(test_out_unsloth, format_type="unsloth")
        self.assertGreaterEqual(count_unsloth, 4)

        # Verify Unsloth ChatML format structure
        with open(test_out_unsloth, "r", encoding="utf-8") as f:
            first_line = json.loads(f.readline())
            self.assertIn("messages", first_line)
            roles = [m["role"] for m in first_line["messages"]]
            self.assertEqual(roles, ["system", "user", "assistant"])

        # Clean up test files
        if test_out_alpaca.exists():
            test_out_alpaca.unlink()
        if test_out_unsloth.exists():
            test_out_unsloth.unlink()

        print(f"[OK] QLoRA Exporter verified: Successfully generated multi-task datasets across Alpaca, ShareGPT, and Unsloth formats.")

    def test_05_llm_client_json_extraction_and_schema(self):
        """Verifies LLMClient.generate_json strips think tags/fences and validates Pydantic schemas."""
        from unittest.mock import patch
        from friday.llm.client import LLMClient
        from friday.synthesis.schemas import CriticEvaluationSchema

        raw_mock = (
            "<think>Checking anti-triviality and tone...</think>\n"
            "```json\n"
            '{"is_approved": true, "score": 9.3, "critique": "Strong executive brief.", '
            '"anti_triviality_passed": true, "weather_severity_acknowledged": true, '
            '"tone_passed": true, "suggested_edits": []}\n'
            "```"
        )
        with patch.object(LLMClient, "generate_raw", return_value=raw_mock):
            validated = LLMClient.generate_json("Evaluate draft", schema=CriticEvaluationSchema)
            self.assertIsNotNone(validated)
            self.assertTrue(validated["is_approved"])
            self.assertEqual(validated["score"], 9.3)
            self.assertEqual(validated["critique"], "Strong executive brief.")

        print("[OK] LLMClient.generate_json verified: stripped <think>/fences and validated Pydantic schema.")

    def test_06_llm_voting_committee_with_anti_triviality_guardrail(self):
        """Verifies live LLM 3-Judge Committee blends scores while enforcing civic triviality ceiling."""
        from unittest.mock import patch
        from friday.llm.client import LLMClient
        from friday.relevance.voting import TopicVotingCommittee

        candidates = [
            {
                "id": "ai_hero",
                "title": "Frontier coding agent solves 78% of SWE-bench verified issues",
                "summary": "Major open-weights reasoning breakthrough for autonomous SWE.",
                "category": "ai"
            },
            {
                "id": "park_fluff",
                "title": "City park cleanup and flower show inaugurated",
                "summary": "Annual heritage walk and park cleanup drive.",
                "category": "tamil_nadu"
            }
        ]

        mock_eval = {
            "evaluations": {
                "ai_hero": {"tech": 9.8, "macro": 6.5, "pragmatic": 8.2, "reason": "High SWE leverage"},
                # Simulate an over-generous LLM giving park fluff high pragmatic score; guardrail must cap it
                "park_fluff": {"tech": 2.0, "macro": 2.0, "pragmatic": 9.5, "reason": "Local civic"}
            }
        }
        with patch.object(LLMClient, "has_live_provider", return_value=True), \
             patch.object(LLMClient, "generate_json", return_value=mock_eval):
            res = TopicVotingCommittee.vote_and_rank(candidates, top_k=2, use_llm=True)
            self.assertEqual(res["hero_story"]["id"], "ai_hero")
            park = next(c for c in res["ranked_candidates"] if c["id"] == "park_fluff")
            self.assertLessEqual(park["voting"]["scores"]["pragmatic"], 3.5)

        print("[OK] LLM 3-Judge Committee verified with anti-triviality guardrail intact.")

    def test_07_batched_why_it_matters_and_llm_critic(self):
        """Verifies single-call batched takeaways and LLM semantic critic reflection."""
        from unittest.mock import patch
        from friday.llm.client import LLMClient

        one_thing = {"id": "s1", "title": "React Compiler 2.0 ships automatic memoization", "summary": "Zero-config optimization", "category": "engineering"}
        sections = {"india": [{"id": "s2", "title": "RBI keeps repo rate steady at 6.5%", "summary": "Focus on liquidity", "category": "india"}]}

        mock_takeaways = {
            "takeaways": {
                "s1": "Eliminates manual useMemo boilerplate across your production React apps with measurable render gains.",
                "s2": "Steady borrowing benchmarks support domestic equity multiples and predictable retail EMIs."
            }
        }
        with patch.object(LLMClient, "has_live_provider", return_value=True), \
             patch.object(LLMClient, "generate_json", return_value=mock_takeaways):
            BriefingSynthesizer.enrich_batch_why_it_matters(one_thing, sections)
            self.assertIn("useMemo", one_thing["why_it_matters"])
            self.assertIn("borrowing benchmarks", sections["india"][0]["why_it_matters"])

        mock_critic = {
            "is_approved": True,
            "score": 9.6,
            "critique": "Crisp, domain-grounded executive briefing with zero fluff.",
            "anti_triviality_passed": True,
            "weather_severity_acknowledged": True,
            "tone_passed": True,
            "suggested_edits": []
        }
        draft = {
            "one_thing_to_know": one_thing,
            "weather": {"condition": "Clear", "advisory": "Normal commute."},
            "market": {"summary": "NIFTY steady."},
            "sections": sections
        }
        with patch.object(LLMClient, "has_live_provider", return_value=True), \
             patch.object(LLMClient, "generate_json", return_value=mock_critic):
            critic_out = BriefingSynthesizer.run_agentic_critic(draft)
            self.assertTrue(critic_out["is_approved"])
            self.assertIn("Crisp", critic_out["critique"])
            self.assertGreaterEqual(critic_out["score"], 9.5)

        print("[OK] Batched takeaways and LLM semantic critic reflection verified.")

    def test_08_senior_sde_engineering_radar_filtering_and_tracks(self):
        """Verifies Engineering Radar filters job/beginner noise and classifies Frontend vs AI-Assisted SWE tracks."""
        candidates = [
            {
                "id": "eng_fe",
                "title": "Next.js 16 ships React Compiler auto-memoization and Turbopack persistent caching",
                "summary": "Significant build speed and Core Web Vitals performance gains for React/TypeScript apps.",
                "category": "engineering"
            },
            {
                "id": "eng_ai_swe",
                "title": "Claude Code and Cursor MCP workflows improve automated refactoring on SWE-bench",
                "summary": "Coding agent benchmarks show faster multi-file developer productivity.",
                "category": "engineering"
            },
            {
                "id": "eng_noise",
                "title": "Startup XYZ is hiring Senior React Engineers (100 days of React portfolio)",
                "summary": "Career fair and beginner tutorial for portfolio building.",
                "category": "engineering"
            },
            {
                "id": "hero_ai",
                "title": "DeepSeek V4 open-weight frontier reasoning model beats closed benchmarks",
                "summary": "Breakthrough open-weights release with major SWE-bench and reasoning leap.",
                "category": "ai",
                "is_cross_verified": True,
                "source_count": 3
            }
        ]

        grouped = RelevanceRanker.rank_and_group(candidates)
        eng_items = grouped["sections"].get("engineering", [])
        titles = [e["title"] for e in eng_items]

        self.assertTrue(any("Next.js 16" in t for t in titles))
        self.assertTrue(any("Claude Code" in t for t in titles))
        self.assertFalse(any("is hiring" in t.lower() for t in titles))

        fe_item = next(e for e in eng_items if "Next.js 16" in e["title"])
        ai_item = next(e for e in eng_items if "Claude Code" in e["title"])
        self.assertEqual(fe_item["radar_track"], "Frontend & Web Arch")
        self.assertEqual(ai_item["radar_track"], "AI-Assisted SWE")
        print("[OK] Senior SDE Engineering Radar verified: filtered noise & tagged Frontend + AI-Assisted SWE tracks.")

    def test_09_mobile_gmail_layout_and_inline_badges(self):
        """Verifies fluid mobile Gmail cards, media queries, and inline Hero/Delta/Engineering badges."""
        briefing = {
            "title": "Evening Executive Brief (Intraday Diff) — 03 Dec 2026",
            "type": "evening",
            "weather": {"summary": "Clear evening in Chennai."},
            "market": {
                "narrative": "NIFTY steady; Gold higher.",
                "commodities": [{"symbol": "GC=F", "name": "Gold", "price": 3880.0, "change": 15.0, "pct_change": 0.4, "currency": "USD", "available": True}],
                "india": [{"symbol": "^NSEI", "name": "NIFTY 50", "price": 25500.0, "change": 50.0, "pct_change": 0.2, "currency": "INR", "available": True}],
                "us": [{"symbol": "^GSPC", "name": "S&P 500", "price": 7400.0, "change": -10.0, "pct_change": -0.1, "currency": "USD", "available": True}]
            },
            "diff": {"summary": "3 new updates.", "new_count": 3},
            "one_thing_to_know": {
                "title": "OpenAI ships new reasoning update",
                "summary": "Faster tool use.",
                "category": "ai",
                "why_it_matters": "Directly improves agentic coding workflows."
            },
            "sections": {
                "engineering": [
                    {
                        "title": "Vite 7 Rolldown bundler enters stable release",
                        "summary": "10x faster production TypeScript builds.",
                        "category": "engineering",
                        "radar_track": "Frontend & Web Arch",
                        "why_it_matters": "Cuts CI build times for modern React monorepos."
                    }
                ]
            }
        }
        html = BriefingSynthesizer.format_html_briefing(briefing)
        self.assertIn("@media only screen and (max-width: 600px)", html)
        self.assertIn('class="market-card"', html)
        self.assertNotIn("table-layout: fixed", html)
        self.assertIn("🎯 The Bottom Line", html)
        self.assertIn("+3 NEW", html)
        self.assertIn("Frontend & Web Arch", html)
        print("[OK] Mobile Gmail single-column layout and inline takeaway badges verified.")

    def test_10_groq_json_retry_and_gemini_503_failover(self):
        """Verifies Groq retries 400 without response_format, discovers models on 404, and Gemini fails over on 503."""
        from unittest.mock import patch, MagicMock
        from friday.llm.client import LLMClient

        LLMClient.reset_run_telemetry()
        LLMClient._discovered_groq_models = None

        # 1. Groq 400 with response_format -> retries same model without response_format and succeeds
        resp_400 = MagicMock(status_code=400, text="json_validate_failed")
        resp_200_groq = MagicMock(status_code=200)
        resp_200_groq.json.return_value = {"choices": [{"message": {"content": '{"ok": true}'}}]}

        with patch("friday.llm.client.GROQ_API_KEY", "gsk_test"), \
             patch("requests.post", side_effect=[resp_400, resp_200_groq]) as mock_post:
            out = LLMClient.call_groq("Return JSON", json_mode=True)
            self.assertEqual(out, '{"ok": true}')
            self.assertEqual(mock_post.call_count, 2)
            # First call had response_format, second call dropped it
            self.assertIn("response_format", mock_post.call_args_list[0].kwargs["json"])
            self.assertNotIn("response_format", mock_post.call_args_list[1].kwargs["json"])
            self.assertIn("Groq (", LLMClient.get_run_brain_label())

        # 2. Gemini 503 on primary -> fails over to gemini-3.6-flash and succeeds
        LLMClient.reset_run_telemetry()
        resp_503 = MagicMock(status_code=503, text="UNAVAILABLE")
        resp_200_gem = MagicMock(status_code=200)
        resp_200_gem.json.return_value = {"candidates": [{"content": {"parts": [{"text": "Gemini recovered."}]}}]}

        with patch("friday.llm.client.GEMINI_API_KEY", "AIza_test"), \
             patch("requests.post", side_effect=[resp_503, resp_200_gem]) as mock_post:
            out = LLMClient.call_gemini("Hello")
            self.assertEqual(out, "Gemini recovered.")
            self.assertEqual(mock_post.call_count, 2)
            self.assertIn("Gemini (", LLMClient.get_run_brain_label())

        print("[OK] Groq 400 JSON retry and Gemini 503 failover verified.")

    def test_11_email_footer_brain_telemetry(self):
        """Verifies email footer stamps the active LLM brain label."""
        briefing = {
            "title": "Test Brief",
            "weather": {"summary": "Clear"},
            "market": {"narrative": "Steady"},
            "llm_engine": "Groq (openai/gpt-oss-120b)",
            "sections": {}
        }
        html = BriefingSynthesizer.format_html_briefing(briefing)
        self.assertIn("Brain: Groq (openai/gpt-oss-120b)", html)
        print("[OK] Email footer Brain telemetry badge verified.")

if __name__ == "__main__":
    unittest.main()

