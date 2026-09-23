"""
FRIDAY 2.0 - Briefing Synthesizer
Generates personalized 5-minute comprehensive executive briefings tailored to Keertivaas
(Senior SDE + Frontend Engineer + AI/ML MTech Student in Chennai).
All timings strictly in IST.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from friday.config import USER_NAME, get_ist_now
from friday.relevance.ranker import RelevanceRanker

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
        """Tailors takeaways directly to Keertivaas's professional and academic focus."""
        cat = story.get("category", "")
        title = story.get("title", "").lower()
        summary = story.get("summary", "").lower()
        text = f"{title} {summary}"

        if cat == "ai":
            if any(k in text for k in ["open source", "weights", "llama", "deepseek", "qwen", "mistral"]):
                return "Expands state-of-the-art open weights; directly viable for local inference and private agent pipelines."
            elif any(k in text for k in ["agent", "agents", "reasoning", "coding", "copilot", "autonomous", "swe-bench"]):
                return "Material milestone in autonomous agent architectures; directly relevant to your daily SDE work and FRIDAY."
            elif any(k in text for k in ["nvidia", "chip", "datacenter", "tpu", "gpu", "blackwell", "semiconductor"]):
                return "Compute infrastructure inflection: sets pricing and availability bounds for production model training."
            elif any(k in text for k in ["anthropic", "claude", "openai", "gpt", "gemini", "deepmind"]):
                return "Frontier lab benchmark advance: raises capability ceilings for complex reasoning and tool execution."
            return "Key progression in generative AI capabilities affecting tooling and production architectures."

        elif cat == "engineering":
            if any(k in text for k in ["react", "next.js", "frontend", "ui", "component", "css", "bundle", "rendering", "vdom"]):
                return "Direct frontend architecture impact: affects React paradigms, rendering performance, and client state design."
            elif any(k in text for k in ["rust", "golang", "copilot", "developer productivity", "ci/cd", "tooling", "typescript"]):
                return "High-yield engineering efficiency update: refines developer velocity and system reliability for senior SDE stacks."
            return "Senior engineering update with direct relevance to modern full-stack web architectures and dev productivity."

        elif cat == "mtech":
            if any(k in text for k in ["attention", "transformer", "social reasoning", "graph", "retrieval", "rag", "eval"]):
                return "Worth studying for your MTech: introduces a distinct architectural or empirical approach to NLP/LLMs."
            return "Notable arXiv NLP research: provides theoretical grounding or novel benchmarking relevant to your MTech coursework."

        elif cat == "tamil_nadu":
            if any(k in text for k in ["rain", "monsoon", "flood", "weather", "cyclone", "waterlogging", "storm"]):
                return "Do I need to care tomorrow? YES: Active rain advisory — anticipate waterlogging and plan commute accordingly."
            elif any(k in text for k in ["metro", "traffic", "flyover", "bus", "transport", "transit", "road"]):
                return "Chennai transit alert: direct impact on urban commute corridors and municipal transport."
            elif any(k in text for k in ["power", "shutdown", "water", "civic", "corporation", "chennai"]):
                return "Chennai civic advisory: service disruption or infrastructure maintenance affecting local routines."
            return "Regional governance shift: monitors state policy adjustments and public infrastructure progress in Tamil Nadu."

        elif cat == "india":
            if any(k in text for k in ["rbi", "inflation", "gdp", "interest rate", "repo", "budget", "tax"]):
                return "Monetary and macroeconomic lever: directly affects domestic liquidity, corporate borrowing, and index momentum."
            elif any(k in text for k in ["supreme court", "high court", "legal", "constitution", "verdict"]):
                return "Significant constitutional/legal precedent shaping regulatory compliance and governance standards in India."
            elif any(k in text for k in ["ukraine", "wheat", "trade", "oil", "export", "import", "sanction", "supply"]):
                return "Commodity and foreign trade impact: directly influences domestic supply chains and food inflation."
            elif any(k in text for k in ["election", "parliament", "bill", "lok sabha", "policy"]):
                return "Central policy development influencing industrial incentives and national statutory framework."
            return "Factual national development: tracks material changes in domestic economic and statutory posture."

        elif cat == "world":
            if any(k in text for k in ["war", "conflict", "strike", "missile", "military", "israel", "gaza", "houthis", "iran", "ukraine", "russia"]):
                return "Elevates geopolitical risk premium across international shipping lanes and energy supply lines."
            elif any(k in text for k in ["china", "taiwan", "tariff", "trade war", "sanction"]):
                return "Strategic trade and semiconductor friction point with direct ramifications for global tech markets."
            elif any(k in text for k in ["fed", "rate cut", "powell", "treasury", "dollar", "inflation"]):
                return "Global macro anchor: shifts US Dollar Index and sets cross-border capital flow trajectories into emerging markets."
            elif any(k in text for k in ["election", "parliament", "vote", "summit", "treaty"]):
                return "International diplomatic alignment shift influencing bilateral pacts and multinational trade accords."
            return "Major global event: material change in international diplomacy or macroeconomic stability."

        elif cat == "wildcard":
            return "Consumer tech / entertainment highlight: notable ecosystem release or culture pulse."

        return "Material intelligence signal requiring executive awareness."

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

        # Build email-safe table rows (4 per row)
        chunk_size = 4
        chunks = [featured_quotes[i:i + chunk_size] for i in range(0, len(featured_quotes), chunk_size)]
        
        table_rows_html = ""
        for chunk in chunks:
            tds_html = ""
            for m in chunk:
                color = "#00e676" if m.get("change", 0) >= 0 else "#ff5252"
                sign = "+" if m.get("change", 0) >= 0 else ""
                prefix = "$" if m.get("currency") == "USD" else "₹"
                pct_str = f"{sign}{m.get('pct_change')}%"
                tds_html += f"""
                <td width="25%" align="center" style="padding: 5px; vertical-align: top;">
                    <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 10px 6px; text-align: center;">
                        <div style="font-size: 11px; color: #8892b0; text-transform: uppercase; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{m.get('name', m.get('symbol'))}</div>
                        <div style="font-size: 14px; font-weight: bold; color: #f8f9fa; margin: 3px 0;">{prefix}{m.get('price')}</div>
                        <div style="font-size: 11px; color: {color}; font-weight: 700;">{pct_str}</div>
                    </div>
                </td>
                """
            # Pad empty cells if chunk < 4
            while len(chunk) < 4:
                tds_html += '<td width="25%"></td>'
                chunk.append({})
            table_rows_html += f"<tr>{tds_html}</tr>"

        market_table_html = f"""
        <table width="100%" cellpadding="0" cellspacing="0" border="0" style="table-layout: fixed; margin-top: 10px;">
            {table_rows_html}
        </table>
        """

        # "One Thing You Should Know" Hero Card (Email-safe table header)
        one_thing_html = ""
        if one_thing:
            ot_why = one_thing.get("why_it_matters") or cls.generate_why_it_matters(one_thing)
            ot_source = one_thing.get("primary_source", "Verified Source")
            one_thing_html = f"""
            <div style="background: linear-gradient(135deg, rgba(255, 183, 3, 0.14) 0%, rgba(255, 183, 3, 0.04) 100%); border: 1px solid #ffb703; border-radius: 12px; padding: 20px; margin-bottom: 26px; box-shadow: 0 4px 24px rgba(255, 183, 3, 0.15);">
                <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom: 10px;">
                    <tr>
                        <td align="left" style="font-size: 11px; font-weight: 800; color: #ffb703; letter-spacing: 1.5px; text-transform: uppercase;">
                            ⭐ ONE THING YOU SHOULD KNOW
                        </td>
                        <td align="right" style="font-size: 10px; color: #ffb703cc; font-family: monospace; font-weight: 700;">
                            30 SEC READ
                        </td>
                    </tr>
                </table>
                <h3 style="margin: 0 0 10px 0; font-size: 18px; color: #ffffff; line-height: 1.4; font-weight: 700;">
                    <a href="{one_thing.get('url', '#')}" target="_blank" style="color: #ffffff; text-decoration: none;">{one_thing.get('title')}</a>
                </h3>
                <div style="font-size: 11px; color: #ffb70399; margin-bottom: 8px; text-transform: uppercase; font-weight: 600;">Source: {ot_source}</div>
                <p style="margin: 0 0 14px 0; font-size: 13px; color: #cbd5e1; line-height: 1.6;">{one_thing.get('summary')}</p>
                <div style="background: rgba(0,0,0,0.35); border-left: 3px solid #ffb703; padding: 10px 14px; border-radius: 0 6px 6px 0;">
                    <div style="color: #ffb703; font-size: 11px; text-transform: uppercase; font-weight: 800; letter-spacing: 0.5px;">The Bottom Line:</div>
                    <div style="color: #f8fafc; font-size: 13px; margin-top: 3px; line-height: 1.5;">{ot_why}</div>
                </div>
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
                why = item.get("why_it_matters") or cls.generate_why_it_matters(item)
                src = item.get("primary_source", "Source")
                items_html += f"""
                <li style="margin-bottom: 14px; color: #cbd5e1; line-height: 1.55; font-size: 13px;">
                    <strong><a href="{item.get('url', '#')}" target="_blank" style="color: #f1f5f9; text-decoration: none; font-size: 14px;">{item.get('title')}</a></strong>
                    <span style="font-size: 11px; color: #94a3b8; margin-left: 6px;">({src})</span>
                    <div style="color: #94a3b8; font-size: 12px; margin-top: 4px; line-height: 1.5;">{item.get('summary')}</div>
                    <div style="color: {accent_color}; font-size: 12px; margin-top: 4px; line-height: 1.4;">→ <em>{why}</em></div>
                </li>
                """

            sections_html += f"""
            <div style="margin-bottom: 24px; padding: 16px 18px; background: rgba(255,255,255,0.02); border-left: 4px solid {accent_color}; border-radius: 0 10px 10px 0; border: 1px solid rgba(255,255,255,0.06); border-left-width: 4px;">
                <div style="font-size: 13px; font-weight: 800; color: {accent_color}; letter-spacing: 1px; margin-bottom: 3px;">{cat_title}</div>
                <div style="font-size: 11px; color: #64748b; margin-bottom: 12px;">{cat_sub}</div>
                <ul style="margin: 0; padding-left: 18px;">
                    {items_html}
                </ul>
            </div>
            """

        diff_section_html = ""
        if diff_data:
            diff_section_html = f"""
            <div style="background: rgba(255, 183, 3, 0.06); border: 1px solid rgba(255, 183, 3, 0.3); border-radius: 10px; padding: 16px 18px; margin-bottom: 24px;">
                <div style="font-size: 11px; color: #ffb703; font-weight: 800; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px;">⚡ Intraday Difference Engine (Since 10:00 IST)</div>
                <div style="font-size: 13px; color: #e2e8f0; line-height: 1.6;">{diff_data.get('summary', 'Material changes tracked.')}</div>
            </div>
            """

        market_narrative = market.get('narrative', market.get('summary', 'Market data nominal.'))

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
        </head>
        <body style="margin: 0; padding: 24px 10px; background: #070d19; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #f8f9fa;">
            <div style="max-width: 760px; margin: 0 auto; background: #0d1b2a; border: 1px solid rgba(100, 255, 218, 0.25); border-radius: 14px; padding: 28px; box-shadow: 0 12px 36px rgba(0,0,0,0.65);">
                
                <!-- Header (Email-safe table) -->
                <div style="border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 18px; margin-bottom: 22px;">
                    <table width="100%" cellpadding="0" cellspacing="0" border="0">
                        <tr>
                            <td align="left">
                                <h1 style="margin: 0; font-size: 24px; color: #64ffda; letter-spacing: 1.5px; font-weight: 800;">FRIDAY 2.0</h1>
                                <div style="font-size: 13px; color: #ccd6f6; margin-top: 4px;">{title} for <strong>{USER_NAME}</strong></div>
                                <div style="font-size: 11px; color: #64748b; margin-top: 2px;">{date_str}</div>
                            </td>
                            <td align="right" style="vertical-align: top;">
                                <span style="font-size: 11px; background: rgba(100,255,218,0.12); color: #64ffda; border: 1px solid #64ffda66; padding: 4px 10px; border-radius: 12px; font-weight: 600; white-space: nowrap;">⏱️ ~5 min comprehensive read</span>
                            </td>
                        </tr>
                    </table>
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
                    FRIDAY 2.0 • Curated for Keertivaas • All timings in IST
                </div>
            </div>
        </body>
        </html>
        """
        return html

    @classmethod
    def synthesize_morning_brief(
        cls,
        weather: Dict[str, Any],
        market: Dict[str, Any],
        ranked_stories: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Assembles the 10:00 AM IST Morning Briefing."""
        date_str = get_ist_now().strftime("%Y-%m-%d")
        briefing_id = f"morning_{date_str}"

        # Group stories into dynamic sections and select "One Thing To Know"
        grouped = RelevanceRanker.rank_and_group(ranked_stories)
        one_thing = grouped.get("one_thing_to_know")
        sections = grouped.get("sections", {})

        # Ensure "why_it_matters" is populated
        if one_thing and not one_thing.get("why_it_matters"):
            one_thing["why_it_matters"] = cls.generate_why_it_matters(one_thing)
        for cat, items in sections.items():
            for item in items:
                if not item.get("why_it_matters"):
                    item["why_it_matters"] = cls.generate_why_it_matters(item)

        lead_headline = one_thing.get("title", "Overnight developments nominal") if one_thing else "Overnight developments nominal"
        market_sum = market.get("summary", "Markets steady.")
        summary = f"10:00 IST Brief: {lead_headline}. {market_sum} {weather.get('advisory', '')}"

        briefing_data = {
            "id": briefing_id,
            "type": "morning",
            "title": f"Morning Executive Brief (10:00 IST) — {get_ist_now().strftime('%d %b %Y')}",
            "summary": summary,
            "weather": weather,
            "market": market,
            "one_thing_to_know": one_thing,
            "sections": sections,
            "stories": ranked_stories[:15],
            "timestamp": get_ist_now().isoformat()
        }

        briefing_data["html_content"] = cls.format_html_briefing(briefing_data)
        return briefing_data
