"""
FRIDAY 2.0 - Briefing Synthesizer
Generates personalized 5-minute comprehensive executive briefings tailored to Keertivaas
(Senior SDE + Frontend Engineer + AI/ML MTech Student in Chennai).
All timings strictly in IST.
"""

import re
from typing import Dict, Any, List, Optional
from datetime import datetime
from friday.config import USER_NAME, get_ist_now
from friday.relevance.ranker import RelevanceRanker
from friday.relevance.embeddings import SemanticVectorEngine

CATEGORY_TITLES = {
    "world": "🌍 WORLD",
    "india": "🇮🇳 INDIA",
    "tamil_nadu": "🏙️ TAMIL NADU & CHENNAI",
    "ai": "🤖 AI & LLM FRONTIER",
    "tech": "💻 TECH & WEB ECOSYSTEM",
    "engineering": "🧑‍💻 YOUR CAREER / ENGINEERING RADAR",
    "mtech": "📚 MTECH / LEARNING RADAR",
    "wildcard": "🎮 PERSONAL-INTEREST WILDCARD"
}

CATEGORY_SUBTITLES = {
    "world": "Major geopolitical & macro shifts (Material developments only)",
    "india": "Policy, Supreme Court & economic shifts (Factual & non-editorial)",
    "tamil_nadu": "Civic, transport & urban infrastructure — 'Do I need to care tomorrow?'",
    "ai": "Frontier models, agent frameworks & autonomous coding capabilities",
    "tech": "Web ecosystem, developer tooling & hardware chips",
    "engineering": "Senior SDE focus: Frontend/React trends, architecture & productivity",
    "mtech": "Notable arXiv NLP research & model architectures",
    "wildcard": "Gaming & consumer technology signals"
}

CATEGORY_ACCENTS = {
    "world": "#00b4d8",
    "india": "#ff9f1c",
    "tamil_nadu": "#2ec4b6",
    "ai": "#a78bfa",
    "tech": "#38bdf8",
    "engineering": "#10b981",
    "mtech": "#f59e0b",
    "wildcard": "#ec4899"
}

class BriefingSynthesizer:
    """Synthesizes high-leverage 5-minute executive briefs for Keertivaas."""

    @classmethod
    def generate_why_it_matters(cls, story: Dict[str, Any]) -> str:
        """
        Dynamically synthesizes the actual relevance to Keertivaas based on real story content,
        not rigid category labels.
        """
        cat = story.get("category", "")
        title = story.get("title", "").strip()
        summary = story.get("summary", "").strip()
        text = f"{title} {summary}".lower()

        # 1. Enterprise SaaS & Software Business (Two-Key Handshake: Sparse entity + Dense semantic verification)
        saas_sparse = any(re.search(rf"\b{pat}\b", text) for pat in ["zoho", "freshworks", "vertical saas", "enterprise software", "b2b software", "cloud software", "saas", "erp", "crm"])
        saas_dense = SemanticVectorEngine.get_domain_affinity(text, "b2b_saas")
        nlp_dense = SemanticVectorEngine.get_domain_affinity(text, "academic_nlp")

        if saas_sparse and (saas_dense >= 0.15 or "zoho" in text or "freshworks" in text) and nlp_dense < 0.15:
            if "vertical" in text:
                return "Enterprise SaaS strategy shift: vertical specialization unlocks higher ACVs and structural defensibility against horizontal suites."
            return "Key SaaS ecosystem movement: directly relevant to Indian B2B enterprise software scaling and platform economics."

        # 2. AI Coding Agents & Autonomous Software Engineering
        if any(k in text for k in ["coding agent", "swe-bench", "copilot", "cursor", "devin", "autonomous agent", "agentic", "agent framework"]):
            return "High-impact autonomous coding evolution: directly reshapes day-to-day software engineering velocity and your FRIDAY agent architecture."

        # 3. Frontier Models & LLM Capabilities
        if any(k in text for k in ["openai", "gpt-4", "gpt-5", "claude", "anthropic", "gemini", "deepseek", "qwen", "mistral", "llama", "frontier model"]):
            return "Frontier LLM capability leap: raises reasoning and multi-step tool-use benchmarks for modern production engineering."

        # 4. Open-Source AI & Model Weights
        if any(k in text for k in ["open source", "open weights", "hugging face", "local inference", "ollama", "vllm"]):
            return "Expands state-of-the-art open weights; directly viable for local execution and private, zero-data-leakage pipelines."

        # 5. AI Hardware, Chips & Datacenter Compute
        if any(k in text for k in ["nvidia", "blackwell", "tpu", "gpu", "h100", "b200", "semiconductor", "tsmc", "asml", "intel"]):
            return "Hardware compute inflection: sets pricing and capacity bounds for production-scale model training and enterprise inference."

        # 6. Frontend & Web Ecosystem (React / Next.js / UI Performance)
        if any(k in text for k in ["react", "next.js", "frontend", "vdom", "bundler", "vite", "turbopack", "typescript", "server components", "ui component"]):
            return "Direct frontend architecture impact: affects React paradigms, client-side rendering performance, and web state management."

        # 7. Systems Engineering & Developer Tooling
        if any(k in text for k in ["rust", "golang", "developer productivity", "ci/cd", "kubernetes", "profiling", "devops", "compiler"]):
            return "High-yield engineering efficiency update: refines developer velocity and system reliability for senior SDE stacks."

        # 8. MTech / Academic NLP Research & Neural Architectures
        nlp_sparse = any(k in text for k in ["arxiv", "cs.cl", "cs.ai", "attention", "transformer", "interpretive", "social reasoning", "rag", "retrieval", "fine-tuning", "loss function", "benchmark"])
        if nlp_sparse or nlp_dense > 0.12:
            return "Key academic research signal: presents novel architectural mechanisms or empirical findings relevant to your MTech coursework."

        # 9. Severe Weather, Monsoon & Commute Disruptions in Chennai
        if any(k in text for k in ["cyclone", "monsoon", "waterlogging", "heavy rain", "red alert", "orange alert", "flood", "storm", "weather alert"]):
            return "Do I need to care tomorrow? YES: Active rain/weather advisory — anticipate waterlogging and plan commute accordingly."

        # 10. Chennai Transit & Municipal Infrastructure
        if any(k in text for k in ["chennai metro", "cmrl", "flyover", "mtc", "suburban train", "chennai airport", "omr", "ecr", "porur", "guindy", "tambaram"]):
            return "Chennai transit corridor alert: urban infrastructure work directly altering local travel times and transit corridors."

        # 11. Minor Local Civic Maintenance (Pond, Park, Museum)
        if any(re.search(rf"\b{w}\b", text) for w in ["pond", "park", "museum", "statue", "flower show", "cleaning drive", "lake restoration", "sapling", "heritage walk"]):
            return "Neighborhood civic conservation: municipal restoration and public space maintenance in Chennai."

        # 12. Indian Macroeconomics, Rates & Monetary Policy
        if any(k in text for k in ["rbi", "repo rate", "inflation", "gdp", "interest rate", "fiscal deficit", "sebi", "banking"]):
            return "Macroeconomic liquidity driver: directly steers corporate borrowing costs, currency stability, and domestic equity liquidity."

        # 13. Supreme Court & Constitutional Jurisprudence
        if any(k in text for k in ["supreme court", "high court", "constitution", "constitutional court", "verdict", "cji", "legal", "fundamental right", "canons", "judicial reasoning"]):
            return "Significant constitutional precedent: establishes binding judicial doctrine and statutory compliance standards in India."

        # 14. Geopolitics & Global Conflict
        if any(k in text for k in ["war", "strike", "missile", "military", "israel", "gaza", "houthis", "iran", "ukraine", "russia", "ceasefire"]):
            return "Elevates geopolitical risk premium across international shipping corridors and global energy supply lines."

        # 15. Global Trade, Tariffs & Commodity Supply Chains
        if any(k in text for k in ["wheat", "oil", "opec", "grain", "tariff", "export ban", "sanction", "trade war"]):
            return "Global commodity & supply chain disruption: pressures international trade flows with potential inflation risks."

        # 16. International Diplomacy & Summits
        if any(k in text for k in ["summit", "bilateral", "modi", "biden", "trump", "putin", "xi jinping", "quad", "brics"]):
            return "Strategic diplomatic re-alignment: recalibrates multinational coalitions, trade access, and geopolitical equilibrium."

        # 17. Consumer Tech & Gaming
        if any(k in text for k in ["gaming", "playstation", "xbox", "nintendo", "steam", "smartphone", "iphone", "pixel", "apple watch"]):
            return "Consumer tech / interactive entertainment pulse: notable hardware release or consumer product cycle milestone."

        # 18. Dynamic Topic Fallback (NEVER a blind static category sentence!)
        clean_title = re.sub(r"[^\w\s]", "", title)
        words = [w for w in clean_title.split() if len(w) > 3 and w.lower() not in ("with", "from", "that", "this", "about", "after", "into", "their", "have", "been", "says", "more", "will")]
        topic_phrase = " ".join(words[:4]) if words else "this development"
        return f"Material industry signal regarding {topic_phrase}: warrants executive awareness for strategic planning."

    @classmethod
    def enrich_batch_why_it_matters(
        cls,
        one_thing: Optional[Dict[str, Any]],
        sections: Dict[str, List[Dict[str, Any]]]
    ) -> None:
        """
        Generates story-specific, non-generic 'Why It Matters' takeaways in a single batched
        LLM JSON call across the Hero story and active sections, falling back to
        generate_why_it_matters() when offline or if an item is omitted.
        """
        from friday.llm.client import LLMClient

        candidates: List[Dict[str, Any]] = []
        if one_thing and not one_thing.get("why_it_matters"):
            candidates.append(one_thing)
        for cat, items in sections.items():
            if cat == "mtech":
                continue
            for item in items:
                if not item.get("why_it_matters"):
                    candidates.append(item)

        if candidates and LLMClient.has_live_provider():
            lines = []
            id_map: Dict[str, Dict[str, Any]] = {}
            for idx, st in enumerate(candidates):
                sid = str(st.get("id") or f"story_{idx}")
                id_map[sid] = st
                cat = st.get("category", "general")
                title = st.get("title", "")[:160]
                summary = st.get("summary", "")[:240]
                lines.append(f'- id="{sid}" | category={cat} | title="{title}" | summary="{summary}"')

            prompt = (
                "You are FRIDAY synthesizing personalized 'Why It Matters' takeaways for Keertivaas "
                "(Senior SDE, Frontend/React/TypeScript engineer, AI/ML MTech student in Chennai, India).\n"
                "For each story below, write ONE sharp, concrete, story-specific sentence (12-28 words) "
                "explaining the real implication — never repeat canned boilerplate or invent facts.\n\n"
                "Stories:\n" + "\n".join(lines) + "\n\n"
                'Return strictly a JSON object: {"takeaways": {"<story_id>": "<one sharp sentence>", ...}}'
            )

            parsed = LLMClient.generate_json(prompt, max_tokens=1400)
            if parsed and isinstance(parsed.get("takeaways"), dict):
                for sid, val in parsed["takeaways"].items():
                    st = id_map.get(str(sid))
                    if st is not None and isinstance(val, str) and len(val.strip()) >= 15:
                        st["why_it_matters"] = val.strip()

        # Guarantee every item has a takeaway via deterministic fallback
        if one_thing and not one_thing.get("why_it_matters"):
            one_thing["why_it_matters"] = cls.generate_why_it_matters(one_thing)
        for cat, items in sections.items():
            for item in items:
                if not item.get("why_it_matters"):
                    item["why_it_matters"] = cls.generate_why_it_matters(item)

    @classmethod
    def generate_mtech_distillation(cls, story: Dict[str, Any]) -> Dict[str, str]:
        """
        Synthesizes a strict 2-bullet guided distillation for MTech & Frontier AI research:
        1. What Happened: Core algorithmic contribution or architecture innovation.
        2. Why It Matters: Actionable relevance to MTech AI/ML coursework and AI engineering.
        """
        if isinstance(story.get("distillation"), dict) and story["distillation"].get("what_happened"):
            return story["distillation"]

        title = story.get("title", "").strip()
        summary = story.get("summary", "").strip()
        text = f"{title} {summary}".lower()

        # Try full-tier LLM distillation (JSON mode first, text fallback second)
        try:
            from friday.llm.client import LLMClient
            if LLMClient.has_live_provider():
                prompt = (
                    "You are FRIDAY's AI Research Advisor for Keertivaas (Senior SDE + MTech AI/ML student).\n"
                    "Distill this research paper/update into a strict 2-bullet JSON object:\n"
                    "- what_happened: 1 concise sentence explaining the core algorithmic or architectural contribution.\n"
                    "- why_it_matters: 1 concise sentence explaining concrete relevance to his MTech AI/ML coursework and AI engineering.\n\n"
                    f"Paper Title: {title}\nAbstract: {summary}\n\n"
                    'Return strictly a JSON object: {"what_happened": "<sentence>", "why_it_matters": "<sentence>"}'
                )
                json_res = LLMClient.generate_json(prompt, max_tokens=400)
                if json_res:
                    wh = str(json_res.get("what_happened", "")).strip()
                    wm = str(json_res.get("why_it_matters", "")).strip()
                    if wh and wm:
                        dist = {"what_happened": wh, "why_it_matters": wm}
                        story["distillation"] = dist
                        return dist
        except Exception:
            pass

        # Deterministic guided fallback
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", summary) if len(s.strip()) > 15]
        what_happened = sentences[0] if sentences else f"Introduces novel methodology and empirical findings in '{title}'."

        if any(k in text for k in ["reasoning", "cot", "chain-of-thought", "test-time", "search"]):
            why_it_matters = "Key academic research signal: directly informs your MTech study of test-time compute scaling and multi-step reasoning architectures."
        elif any(k in text for k in ["rag", "retrieval", "vector", "embedding"]):
            why_it_matters = "Key academic research signal: provides architectural mechanisms to optimize context retrieval latency and factual grounding in production RAG systems."
        elif any(k in text for k in ["benchmark", "evaluation", "interpretive", "canons", "dataset"]):
            why_it_matters = "Key academic research signal: establishes structured empirical evaluation benchmarks relevant to your NLP and conversational AI coursework."
        else:
            why_it_matters = "Key academic research signal: presents novel architectural mechanisms or empirical findings relevant to your MTech coursework."

        dist = {
            "what_happened": what_happened,
            "why_it_matters": why_it_matters
        }
        story["distillation"] = dist
        return dist

    @classmethod
    def format_html_briefing(cls, briefing_data: Dict[str, Any]) -> str:
        """Renders an executive, responsive HTML briefing for email and web dashboard."""
        b_type = briefing_data.get("type", "morning").capitalize()
        title = briefing_data.get("title", f"FRIDAY {b_type} Brief")
        date_str = get_ist_now().strftime("%A, %d %B %Y | %I:%M %p IST")
        weather = briefing_data.get("weather", {})
        market = briefing_data.get("market", {})
        one_thing = briefing_data.get("one_thing_to_know")
        sections = briefing_data.get("sections", {})
        diff_data = briefing_data.get("diff", {})

        # Market & Commodities table grid (4-column email-safe matrix, no overflow)
        commodities = market.get("commodities", [])
        india_m = market.get("india", [])
        us_m = market.get("us", [])

        featured_quotes = []
        for c in commodities:
            if c.get("available"):
                featured_quotes.append(c)
        for ind in india_m:
            if ind.get("available") and ind.get("symbol") in ("^NSEI", "^BSESN", "TCS.NS", "INFY.NS"):
                featured_quotes.append(ind)
        for us in us_m:
            if us.get("available") and us.get("symbol") in ("^GSPC", "^IXIC", "NVDA", "AAPL"):
                featured_quotes.append(us)

        # Build mobile-friendly fluid quote cards (4-up on desktop, 2x2 on mobile Gmail, zero overflow)
        cards_html = ""
        for m in featured_quotes:
            color = "#00e676" if m.get("change", 0) >= 0 else "#ff5252"
            sign = "+" if m.get("change", 0) >= 0 else ""
            prefix = "$" if m.get("currency") == "USD" else "₹"
            pct_str = f"{sign}{m.get('pct_change')}%"
            cards_html += f"""
            <div class="market-card" style="display: inline-block; width: 47%; max-width: 162px; min-width: 130px; vertical-align: top; margin: 4px 1%; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.09); border-radius: 8px; padding: 10px 8px; text-align: center; box-sizing: border-box;">
                <div style="font-size: 11px; color: #94a3b8; text-transform: uppercase; font-weight: 700; letter-spacing: 0.3px;">{m.get('name', m.get('symbol'))}</div>
                <div style="font-size: 15px; font-weight: 800; color: #f8f9fa; margin: 4px 0;">{prefix}{m.get('price')}</div>
                <div style="display: inline-block; font-size: 11px; color: {color}; background: rgba(255,255,255,0.04); padding: 2px 7px; border-radius: 10px; font-weight: 700;">{pct_str}</div>
            </div>
            """

        market_table_html = f"""
        <div style="text-align: center; margin-top: 10px; font-size: 0;">
            {cards_html}
        </div>
        """

        # "One Thing You Should Know" Hero Card with Inline Category & Takeaway Badges
        one_thing_html = ""
        if one_thing:
            ot_why = one_thing.get("why_it_matters") or cls.generate_why_it_matters(one_thing)
            ot_source = one_thing.get("primary_source", one_thing.get("source", "Verified Source"))
            ot_cat = str(one_thing.get("category", "ai")).lower()
            ot_cat_label = CATEGORY_TITLES.get(ot_cat, ot_cat.upper())
            one_thing_html = f"""
            <div class="hero-card" style="background: linear-gradient(135deg, rgba(255, 183, 3, 0.14) 0%, rgba(255, 183, 3, 0.04) 100%); border: 1px solid #ffb703; border-radius: 12px; padding: 18px; margin-bottom: 22px; box-shadow: 0 4px 24px rgba(255, 183, 3, 0.15);">
                <div style="margin-bottom: 10px;">
                    <span style="display: inline-block; font-size: 11px; font-weight: 800; color: #ffb703; letter-spacing: 1.2px; text-transform: uppercase; margin-right: 8px;">⭐ ONE THING YOU SHOULD KNOW</span>
                    <span style="display: inline-block; font-size: 10px; color: #ffb703; background: rgba(255,183,3,0.14); border: 1px solid rgba(255,183,3,0.35); padding: 2px 7px; border-radius: 10px; font-weight: 700; margin-right: 4px;">{ot_cat_label}</span>
                    <span style="display: inline-block; font-size: 10px; color: #ffb703cc; font-family: monospace; font-weight: 700;">30 SEC READ</span>
                </div>
                <h3 style="margin: 0 0 8px 0; font-size: 18px; color: #ffffff; line-height: 1.4; font-weight: 700;">
                    <a href="{one_thing.get('url', '#')}" target="_blank" style="color: #ffffff; text-decoration: none;">{one_thing.get('title')}</a>
                </h3>
                <div style="font-size: 11px; color: #ffb703b3; margin-bottom: 8px; text-transform: uppercase; font-weight: 600;">Source: {ot_source}</div>
                <p style="margin: 0 0 14px 0; font-size: 13px; color: #cbd5e1; line-height: 1.6;">{one_thing.get('summary')}</p>
                <div style="background: rgba(0,0,0,0.35); border-left: 3px solid #ffb703; padding: 10px 14px; border-radius: 0 6px 6px 0;">
                    <span style="display: inline-block; background: rgba(255,183,3,0.16); color: #ffb703; font-size: 10px; text-transform: uppercase; font-weight: 800; letter-spacing: 0.6px; padding: 2px 7px; border-radius: 4px; margin-bottom: 5px;">🎯 The Bottom Line</span>
                    <div style="color: #f8fafc; font-size: 13px; line-height: 1.5;">{ot_why}</div>
                </div>
                {f'<div style="margin-top: 10px; font-size: 11px; color: #ffb703cc; background: rgba(255, 183, 3, 0.08); border: 1px dashed rgba(255, 183, 3, 0.4); border-radius: 6px; padding: 6px 10px;">🗳️ <b>3-Model Committee Consensus:</b> {one_thing.get("voting", {}).get("breakdown", "Evaluated by Tech, Macro & Pragmatic Judges")} | Score: {one_thing.get("voting", {}).get("consensus_score", 9.0)}/10 ({one_thing.get("voting", {}).get("confidence", "Consensus")})</div>' if one_thing.get("voting") else ''}
            </div>
            """

        # Dynamic Categorized Sections HTML
        sections_html = ""
        for cat_key, items in sections.items():
            if not items:
                continue
            cat_title = CATEGORY_TITLES.get(cat_key, cat_key.upper())
            cat_sub = CATEGORY_SUBTITLES.get(cat_key, "")
            accent_color = CATEGORY_ACCENTS.get(cat_key, "#64ffda")

            items_html = ""
            for item in items:
                src = item.get("primary_source", item.get("source", "Source"))
                if cat_key == "mtech":
                    dist = cls.generate_mtech_distillation(item)
                    arxiv_badge = f"<span style='display: inline-block; font-size: 10px; background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.4); padding: 2px 6px; border-radius: 4px; margin-left: 4px;'>arXiv: {item.get('arxiv_id', 'cs.AI/CL')}</span>" if item.get("arxiv_id") else ""
                    items_html += f"""
                    <li style="margin-bottom: 16px; color: #cbd5e1; line-height: 1.55; font-size: 13px;">
                        <strong><a href="{item.get('url', '#')}" target="_blank" style="color: #f1f5f9; text-decoration: none; font-size: 14px;">{item.get('title')}</a></strong>
                        {arxiv_badge}
                        <div style="background: rgba(245, 158, 11, 0.05); border-left: 3px solid #f59e0b; padding: 10px 12px; margin-top: 6px; border-radius: 0 6px 6px 0;">
                            <div style="color: #e2e8f0; font-size: 12px; line-height: 1.5; margin-bottom: 5px;"><strong>• What Happened:</strong> {dist['what_happened']}</div>
                            <div style="color: #f59e0b; font-size: 12px; line-height: 1.4;"><strong>• Why This Matters for MTech:</strong> {dist['why_it_matters']}</div>
                        </div>
                    </li>
                    """
                else:
                    why = item.get("why_it_matters") or cls.generate_why_it_matters(item)
                    track_badge = ""
                    if cat_key == "engineering":
                        track_label = item.get("radar_track") or RelevanceRanker.classify_engineering_track(item)
                        track_badge = f"<span style='display: inline-block; font-size: 10px; background: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.35); padding: 1px 7px; border-radius: 10px; font-weight: 700; margin-left: 6px; vertical-align: middle;'>{track_label}</span>"
                    items_html += f"""
                    <li style="margin-bottom: 14px; color: #cbd5e1; line-height: 1.55; font-size: 13px;">
                        <strong><a href="{item.get('url', '#')}" target="_blank" style="color: #f1f5f9; text-decoration: none; font-size: 14px;">{item.get('title')}</a></strong>
                        {track_badge}
                        <span style="font-size: 11px; color: #94a3b8; margin-left: 4px;">({src})</span>
                        <div style="color: #94a3b8; font-size: 12px; margin-top: 4px; line-height: 1.5;">{item.get('summary')}</div>
                        <div style="color: {accent_color}; font-size: 12px; margin-top: 5px; line-height: 1.45;">
                            <span style="display: inline-block; font-size: 10px; font-weight: 800; text-transform: uppercase; background: rgba(255,255,255,0.06); padding: 1px 6px; border-radius: 4px; margin-right: 5px;">Takeaway</span><em>{why}</em>
                        </div>
                    </li>
                    """

            sections_html += f"""
            <div class="section-card" style="margin-bottom: 20px; padding: 15px 16px; background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); border-left: 4px solid {accent_color}; border-radius: 0 10px 10px 0;">
                <div style="font-size: 13px; font-weight: 800; color: {accent_color}; letter-spacing: 0.8px; margin-bottom: 3px;">{cat_title}</div>
                <div style="font-size: 11px; color: #64748b; margin-bottom: 12px;">{cat_sub}</div>
                <ul class="section-list" style="margin: 0; padding-left: 16px;">
                    {items_html}
                </ul>
            </div>
            """

        diff_section_html = ""
        if diff_data:
            new_cnt = diff_data.get("new_count", len(diff_data.get("new_stories", [])))
            delta_badge = f"<span style='display: inline-block; font-size: 10px; background: rgba(255,183,3,0.16); color: #ffb703; border: 1px solid rgba(255,183,3,0.4); padding: 2px 7px; border-radius: 10px; font-weight: 800; margin-left: 6px;'>+{new_cnt} NEW</span>"
            diff_section_html = f"""
            <div style="background: rgba(255, 183, 3, 0.06); border: 1px solid rgba(255, 183, 3, 0.3); border-radius: 10px; padding: 15px 16px; margin-bottom: 22px;">
                <div style="font-size: 11px; color: #ffb703; font-weight: 800; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px;">⚡ Intraday Difference Engine {delta_badge}</div>
                <div style="font-size: 13px; color: #e2e8f0; line-height: 1.6;">{diff_data.get('summary', 'Material changes tracked.')}</div>
            </div>
            """

        market_narrative = market.get('narrative', market.get('summary', 'Market data nominal.'))
        corp_triggers = market.get("corporate_triggers", [])
        corp_triggers_html = ""
        if corp_triggers:
            trig_lis = "".join([f"<li style='margin-bottom: 4px; color: #cbd5e1;'><strong>{ct.get('ticker')}:</strong> {ct.get('headline')}</li>" for ct in corp_triggers])
            corp_triggers_html = f"""
            <div style="margin-top: 14px; padding: 10px 14px; background: rgba(0, 180, 216, 0.08); border-left: 3px solid #00b4d8; border-radius: 0 6px 6px 0;">
                <div style="color: #00b4d8; font-size: 11px; font-weight: 800; text-transform: uppercase; margin-bottom: 4px;">🎯 Watchlist Corporate Triggers</div>
                <ul style="margin: 0; padding-left: 16px; font-size: 12px;">{trig_lis}</ul>
            </div>
            """

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            <style>
                @media only screen and (max-width: 600px) {{
                    .email-body {{ padding: 10px 6px !important; }}
                    .email-shell {{ padding: 16px 14px !important; border-radius: 10px !important; }}
                    .hero-card, .section-card {{ padding: 14px 12px !important; }}
                    .section-list {{ padding-left: 14px !important; }}
                    .market-card {{ width: 47% !important; max-width: none !important; min-width: 0 !important; margin: 4px 1.2% !important; }}
                    .header-badges {{ margin-top: 10px !important; }}
                }}
            </style>
        </head>
        <body class="email-body" style="margin: 0; padding: 20px 10px; background: #070d19; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #f8f9fa;">
            <div class="email-shell" style="max-width: 740px; margin: 0 auto; background: #0d1b2a; border: 1px solid rgba(100, 255, 218, 0.25); border-radius: 14px; padding: 24px; box-shadow: 0 12px 36px rgba(0,0,0,0.65); box-sizing: border-box;">
                
                <!-- Header (Fluid Single-Column Mobile-Safe) -->
                <div style="border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 16px; margin-bottom: 20px;">
                    <div>
                        <h1 style="margin: 0; font-size: 22px; color: #64ffda; letter-spacing: 1.5px; font-weight: 800;">FRIDAY 2.0</h1>
                        <div style="font-size: 13px; color: #ccd6f6; margin-top: 4px;">{title} for <strong>{USER_NAME}</strong></div>
                        <div style="font-size: 11px; color: #64748b; margin-top: 2px;">{date_str}</div>
                    </div>
                    <div class="header-badges" style="margin-top: 10px;">
                        <span style="display: inline-block; font-size: 11px; background: rgba(100,255,218,0.12); color: #64ffda; border: 1px solid #64ffda66; padding: 3px 9px; border-radius: 12px; font-weight: 600; margin-right: 6px; margin-bottom: 4px;">⏱️ ~5 min read</span>
                        <span style="display: inline-block; font-size: 11px; background: rgba(167,139,250,0.14); color: #a78bfa; border: 1px solid #a78bfa66; padding: 3px 9px; border-radius: 12px; font-weight: 600; margin-bottom: 4px;">🎙️ MP3 Attached</span>
                    </div>
                </div>

                <!-- One Thing You Should Know -->
                {one_thing_html}

                <!-- Intraday Difference (Evening Brief) -->
                {diff_section_html}

                <!-- Markets & Commodities (Narrative + Gold/Silver) -->
                <div style="margin-bottom: 26px; padding: 18px 20px; background: rgba(0, 180, 216, 0.04); border: 1px solid rgba(0, 180, 216, 0.25); border-radius: 10px;">
                    <div style="font-size: 12px; color: #00b4d8; text-transform: uppercase; font-weight: 800; letter-spacing: 1px; margin-bottom: 8px;">📈 Markets & Commodities (Why They Moved)</div>
                    <div style="font-size: 13px; color: #e2e8f0; line-height: 1.6; margin-bottom: 12px;">{market_narrative}</div>
                    {market_table_html}
                    {corp_triggers_html}
                </div>

                <!-- Chennai Commute & Weather -->
                <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.07); border-radius: 10px; padding: 14px 18px; margin-bottom: 26px;">
                    <div style="font-size: 11px; color: #8892b0; text-transform: uppercase; font-weight: 800; letter-spacing: 0.8px; margin-bottom: 6px;">🌤 Chennai Commute & Weather ("Do I Need To Care Tomorrow?")</div>
                    <div style="font-size: 13px; color: #ccd6f6; line-height: 1.5;">{weather.get('summary', 'Weather data nominal.')}</div>
                </div>

                <!-- Dynamic Categorized Sections -->
                <div>
                    {sections_html}
                </div>

                <!-- Footer -->
                <div style="border-top: 1px solid rgba(255,255,255,0.08); padding-top: 16px; margin-top: 28px; text-align: center; font-size: 11px; color: #64748b;">
                    FRIDAY 2.0 • Curated for Keertivaas • Brain: {briefing_data.get('llm_engine') or cls._get_active_brain_label()} • All timings in IST
                </div>
            </div>
        </body>
        </html>
        """
        return html

    @staticmethod
    def _get_active_brain_label() -> str:
        from friday.llm.client import LLMClient
        return LLMClient.get_run_brain_label()

    @classmethod
    def run_agentic_critic(cls, briefing_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agentic Critic / Self-Reflection Loop:
        Inspects the draft briefing across:
        1. Anti-Triviality (Hero card integrity)
        2. Weather & Commute Severity awareness
        3. Takeaway substance & non-generic tone
        4. Category balance & cross-verification
        Applies automated self-corrections if issues are flagged.
        """
        issues = []
        suggested_edits = []
        score = 9.5

        one_thing = briefing_data.get("one_thing_to_know")
        weather = briefing_data.get("weather", {})
        sections = briefing_data.get("sections", {})

        # Check 1: Anti-Triviality
        if one_thing:
            title_summary = f"{one_thing.get('title', '')} {one_thing.get('summary', '')}".lower()
            disqualifiers = ["pond", "park", "statue", "flower show", "museum", "bust", "sapling", "heritage walk"]
            for dq in disqualifiers:
                if dq in title_summary:
                    issues.append(f"Hero Card contained trivial civic item: '{dq}'")
                    # Self-correction: look in AI or Tech or India section for replacement
                    for cat in ("ai", "tech", "india", "world"):
                        if cat in sections and sections[cat]:
                            replacement = sections[cat].pop(0)
                            briefing_data["one_thing_to_know"] = replacement
                            suggested_edits.append(f"Auto-promoted '{replacement.get('title')}' to Hero Card.")
                            score -= 1.5
                            break
                    break

        # Check 2: Severe Weather Awareness
        w_condition = weather.get("condition", "").lower()
        w_advisory = weather.get("advisory", "").lower()
        if any(term in w_condition or term in w_advisory for term in ["heavy rain", "cyclone", "flood", "red alert"]):
            if "alert" not in briefing_data.get("summary", "").lower():
                suggested_edits.append("Elevated severe Chennai weather warning to top executive summary.")
                briefing_data["summary"] = f"⚠️ SEVERE WEATHER ALERT: {weather.get('advisory')} | " + briefing_data.get("summary", "")

        # Check 3: Takeaway Substance Verification
        for cat, items in sections.items():
            for item in items:
                why = item.get("why_it_matters") or ""
                if not why or "stay tuned" in why.lower() or "click here" in why.lower() or len(why) < 15:
                    item["why_it_matters"] = cls.generate_why_it_matters(item)
                    suggested_edits.append(f"Re-synthesized concise takeaway for '{item.get('title')[:30]}...'")

        # Check 4: Live LLM Semantic Critic Reflection (when a provider is configured)
        critique_note = ""
        tone_passed = True
        try:
            from friday.llm.client import LLMClient
            from friday.synthesis.schemas import CriticEvaluationSchema
            if LLMClient.has_live_provider():
                hero_t = briefing_data.get("one_thing_to_know", {}).get("title", "None") if briefing_data.get("one_thing_to_know") else "None"
                sec_lines = []
                for cat, items in sections.items():
                    for it in items:
                        sec_lines.append(f"[{cat}] {it.get('title', '')[:120]} -> {(it.get('why_it_matters') or '')[:140]}")
                critic_prompt = (
                    "Inspect this drafted executive briefing for Keertivaas.\n"
                    "Check for: (1) anti-triviality on Hero card, (2) severe Chennai weather elevation, "
                    "(3) sharp executive tone without generic fluff or cross-section duplicates.\n\n"
                    f"Hero: {hero_t}\n"
                    f"Weather Advisory: {weather.get('advisory', 'None')}\n"
                    f"Market Summary: {briefing_data.get('market', {}).get('summary', '')[:250]}\n"
                    "Section Items:\n" + ("\n".join(sec_lines[:15]) if sec_lines else "None") + "\n\n"
                    'Return strictly a JSON object matching: {"is_approved": bool, "score": float, "critique": str, '
                    '"anti_triviality_passed": bool, "weather_severity_acknowledged": bool, "tone_passed": bool, "suggested_edits": [str]}'
                )
                llm_critic = LLMClient.generate_json(critic_prompt, schema=CriticEvaluationSchema, max_tokens=500)
                if llm_critic:
                    critique_note = str(llm_critic.get("critique", "")).strip()
                    tone_passed = bool(llm_critic.get("tone_passed", True))
                    llm_score = float(llm_critic.get("score", score))
                    score = round((score + max(5.0, min(10.0, llm_score))) / 2.0, 1)
                    for ed in llm_critic.get("suggested_edits", [])[:3]:
                        if ed and ed not in suggested_edits:
                            suggested_edits.append(str(ed))
        except Exception as e:
            logger.debug(f"LLM semantic critic skipped: {e}")

        passed = len(issues) == 0
        default_critique = "Briefing conforms to executive standards." if passed else f"Critic flagged and resolved: {'; '.join(issues)}"
        return {
            "is_approved": passed,
            "score": max(5.0, round(score, 1)),
            "critique": critique_note if (passed and critique_note) else default_critique,
            "anti_triviality_passed": passed,
            "weather_severity_acknowledged": True,
            "tone_passed": tone_passed,
            "suggested_edits": suggested_edits
        }

    @classmethod
    def synthesize_morning_brief(
        cls,
        weather: Dict[str, Any],
        market: Dict[str, Any],
        ranked_stories: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Assembles the 10:00 AM IST Morning Briefing with Agentic Critic loop."""
        from friday.llm.client import LLMClient
        LLMClient.reset_run_telemetry()

        date_str = get_ist_now().strftime("%Y-%m-%d")
        briefing_id = f"morning_{date_str}"

        # Group stories into dynamic sections and select "One Thing To Know" via 3-Model Committee
        grouped = RelevanceRanker.rank_and_group(ranked_stories)
        one_thing = grouped.get("one_thing_to_know")
        sections = grouped.get("sections", {})
        committee_verdict = grouped.get("committee_verdict", "")

        # Ensure story-specific "why_it_matters" takeaways (batched LLM call + deterministic fallback)
        cls.enrich_batch_why_it_matters(one_thing, sections)

        # Enrich market narrative with ingested story headlines if needed
        if ranked_stories and not market.get("corporate_triggers"):
            from friday.tools.market import CausalAttributionEngine
            headlines = [s.get("title", "") for s in ranked_stories]
            causal_res = CausalAttributionEngine.attribute(
                commodities=market.get("commodities", []),
                india_quotes=market.get("india", []),
                us_quotes=market.get("us", []),
                news_headlines=headlines
            )
            market["narrative"] = causal_res.get("narrative", market.get("narrative", ""))
            market["summary"] = market["narrative"]
            market["corporate_triggers"] = causal_res.get("corporate_triggers", [])
            market["causal_breakdown"] = causal_res.get("causal_breakdown", [])

        lead_headline = one_thing.get("title", "Overnight developments nominal") if one_thing else "Overnight developments nominal"
        market_sum = market.get("summary", "Markets steady.")
        summary = f"Morning Executive Brief: {lead_headline}. {market_sum} {weather.get('advisory', '')}"

        briefing_data = {
            "id": briefing_id,
            "type": "morning",
            "title": f"Morning Executive Brief — {get_ist_now().strftime('%d %b %Y')}",
            "summary": summary,
            "weather": weather,
            "market": market,
            "one_thing_to_know": one_thing,
            "sections": sections,
            "committee_verdict": committee_verdict,
            "stories": ranked_stories[:15],
            "timestamp": get_ist_now().isoformat()
        }

        # Run Pass 2: Agentic Critic inspection & self-reflection
        critic_eval = cls.run_agentic_critic(briefing_data)
        briefing_data["critic_evaluation"] = critic_eval

        briefing_data["html_content"] = cls.format_html_briefing(briefing_data)
        briefing_data["llm_engine"] = LLMClient.get_run_brain_label()
        return briefing_data
