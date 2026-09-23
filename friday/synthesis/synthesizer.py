"""
FRIDAY 2.0 - Briefing Synthesizer
Generates personalized 4-5 minute executive briefings tailored to Keertivaas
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
    "tech": "💻 TECH & ECOSYSTEM",
    "engineering": "🧑‍💻 YOUR CAREER / ENGINEERING RADAR",
    "mtech": "📚 MTECH / RESEARCH RADAR",
    "wildcard": "🎮 PERSONAL-INTEREST WILDCARD"
}

CATEGORY_SUBTITLES = {
    "world": "Major geopolitical & macro developments (Material shifts only)",
    "india": "Policy, Supreme Court & economic shifts (Factual & non-editorial)",
    "tamil_nadu": "Civic, transport & commute alerts — 'Do I need to care tomorrow?'",
    "ai": "Models, agent frameworks & coding intelligence relevant to your work",
    "tech": "Web ecosystem, developer tooling & hardware chips",
    "engineering": "Frontend/React trends, senior engineering & productivity",
    "mtech": "Notable arXiv NLP/LLM research & model architectures",
    "wildcard": "Gaming & consumer tech signals"
}

class BriefingSynthesizer:
    """Synthesizes high-leverage 4-5 minute executive briefs for Keertivaas."""

    @classmethod
    def generate_why_it_matters(cls, story: Dict[str, Any]) -> str:
        """Tailors takeaways directly to Keertivaas's professional and academic focus."""
        cat = story.get("category", "")
        title = story.get("title", "").lower()
        summary = story.get("summary", "").lower()

        if cat == "ai":
            if any(k in title or k in summary for k in ["open source", "weights", "llama", "deepseek", "qwen"]):
                return "Expands high-performance open-weight ecosystem; directly viable for local or serverless deployment."
            elif any(k in title or k in summary for k in ["agent", "agents", "reasoning", "coding"]):
                return "Materially shifts autonomous coding/agent capabilities; directly relevant to your SDE work + FRIDAY."
            elif any(k in title or k in summary for k in ["nvidia", "chip", "datacenter", "tpu"]):
                return "Directly impacts AI compute pricing, model training availability, and hardware sector valuations."
            return "Key progression in generative AI capabilities affecting tooling and production architectures."

        elif cat == "engineering":
            if "react" in title or "frontend" in title:
                return "Direct frontend impact: modern React patterns, bundling, or UI architecture shift."
            return "Developer tooling / engineering productivity progression relevant to your senior SDE stack."

        elif cat == "mtech":
            return "Worth knowing for your MTech: notable architectural or empirical NLP finding from arXiv."

        elif cat in ("india", "tamil_nadu"):
            if "chennai" in title or "tamil nadu" in title:
                return "Direct regional relevance: local infrastructure, urban civic change, or transit impact."
            if any(k in title for k in ["rbi", "inflation", "gdp", "tax", "budget"]):
                return "Macroeconomic policy impact directly influencing domestic equity flows and interest rates."
            return "National policy and industrial development affecting Indian economic posture."

        elif cat == "world":
            return "Macro geopolitical shift with potential second-order effects on global trade and market sentiment."

        return "Significant ecosystem signal requiring executive awareness."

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

        # Market & Commodities ticker cards (Narrative + Gold/Silver)
        market_cards_html = ""
        all_market_quotes = (
            market.get("commodities", []) +
            market.get("india", [])[:3] +
            market.get("us", [])[:3]
        )
        for m in all_market_quotes:
            if not m.get("available"):
                continue
            color = "#00e676" if m.get("change", 0) >= 0 else "#ff5252"
            sign = "+" if m.get("change", 0) >= 0 else ""
            prefix = "$" if m.get("currency") == "USD" else "₹"
            market_cards_html += f"""
            <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 8px 12px; margin: 4px; display: inline-block; min-width: 130px;">
                <div style="font-size: 11px; color: #8892b0; text-transform: uppercase;">{m.get('name', m.get('symbol'))}</div>
                <div style="font-size: 14px; font-weight: bold; color: #f8f9fa;">{prefix}{m.get('price')}</div>
                <div style="font-size: 11px; color: {color}; font-weight: 600;">{sign}{m.get('pct_change')}%</div>
            </div>
            """

        # "One Thing You Should Know" Hero Card
        one_thing_html = ""
        if one_thing:
            ot_why = one_thing.get("why_it_matters") or cls.generate_why_it_matters(one_thing)
            one_thing_html = f"""
            <div style="background: linear-gradient(135deg, rgba(255, 183, 3, 0.12) 0%, rgba(255, 183, 3, 0.03) 100%); border: 1px solid #ffb703; border-radius: 10px; padding: 18px; margin-bottom: 24px; box-shadow: 0 4px 20px rgba(255, 183, 3, 0.15);">
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                    <span style="font-size: 11px; font-weight: 800; color: #ffb703; letter-spacing: 1.5px; text-transform: uppercase;">⭐ ONE THING YOU SHOULD KNOW</span>
                    <span style="font-size: 10px; color: #ffb70388; font-family: monospace;">30 SEC READ</span>
                </div>
                <h3 style="margin: 0 0 8px 0; font-size: 17px; color: #ffffff; line-height: 1.4;">
                    <a href="{one_thing.get('url', '#')}" target="_blank" style="color: #ffffff; text-decoration: none;">{one_thing.get('title')}</a>
                </h3>
                <p style="margin: 0 0 10px 0; font-size: 13px; color: #d0d7de; line-height: 1.5;">{one_thing.get('summary')}</p>
                <div style="background: rgba(0,0,0,0.3); border-left: 3px solid #ffb703; padding: 8px 12px; border-radius: 0 4px 4px 0;">
                    <strong style="color: #ffb703; font-size: 11px; text-transform: uppercase;">The Bottom Line:</strong>
                    <div style="color: #f0f6fc; font-size: 12px; margin-top: 2px;">{ot_why}</div>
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

            items_html = ""
            for item in items:
                why = item.get("why_it_matters") or cls.generate_why_it_matters(item)
                src = item.get("primary_source", "Source")
                items_html += f"""
                <li style="margin-bottom: 12px; color: #ccd6f6; line-height: 1.5; font-size: 13px;">
                    <strong><a href="{item.get('url', '#')}" target="_blank" style="color: #e6edf3; text-decoration: none;">{item.get('title')}</a></strong>
                    <span style="font-size: 11px; color: #8892b0; margin-left: 4px;">({src})</span>
                    <div style="color: #8b949e; font-size: 12px; margin-top: 2px;">{item.get('summary')}</div>
                    <div style="color: #64ffda; font-size: 11px; margin-top: 2px;">→ <em>{why}</em></div>
                </li>
                """

            sections_html += f"""
            <div style="margin-bottom: 22px; padding: 14px 16px; background: rgba(255,255,255,0.02); border-left: 3px solid #64ffda; border-radius: 0 8px 8px 0; border: 1px solid rgba(255,255,255,0.05); border-left-width: 3px;">
                <div style="font-size: 12px; font-weight: 800; color: #64ffda; letter-spacing: 1px; margin-bottom: 2px;">{cat_title}</div>
                <div style="font-size: 11px; color: #55627a; margin-bottom: 10px;">{cat_sub}</div>
                <ul style="margin: 0; padding-left: 18px;">
                    {items_html}
                </ul>
            </div>
            """

        diff_section_html = ""
        if diff_data:
            diff_section_html = f"""
            <div style="background: rgba(255, 183, 3, 0.05); border: 1px solid rgba(255, 183, 3, 0.25); border-radius: 8px; padding: 14px 16px; margin-bottom: 20px;">
                <div style="font-size: 11px; color: #ffb703; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 4px;">⚡ Intraday Difference Engine (Since 10:00 IST)</div>
                <div style="font-size: 13px; color: #e0e0e0; line-height: 1.5;">{diff_data.get('summary', 'Material changes tracked.')}</div>
            </div>
            """

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
        </head>
        <body style="margin: 0; padding: 20px; background: #070d19; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #f8f9fa;">
            <div style="max-width: 680px; margin: 0 auto; background: #0d1b2a; border: 1px solid rgba(100, 255, 218, 0.25); border-radius: 12px; padding: 26px; box-shadow: 0 10px 30px rgba(0,0,0,0.6);">
                <!-- Header -->
                <div style="border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 16px; margin-bottom: 20px;">
                    <div style="display: flex; justify-content: space-between; align-items: baseline;">
                        <h1 style="margin: 0; font-size: 22px; color: #64ffda; letter-spacing: 1.5px; font-weight: 800;">FRIDAY 2.0</h1>
                        <span style="font-size: 11px; background: rgba(100,255,218,0.12); color: #64ffda; border: 1px solid #64ffda55; padding: 2px 8px; border-radius: 12px; font-weight: 600;">⏱️ ~4 min read</span>
                    </div>
                    <div style="font-size: 13px; color: #ccd6f6; margin-top: 4px;">{title} for <strong>{USER_NAME}</strong></div>
                    <div style="font-size: 11px; color: #55627a; margin-top: 2px;">{date_str} (IST)</div>
                </div>

                <!-- One Thing You Should Know -->
                {one_thing_html}

                <!-- Intraday Difference (Evening Brief) -->
                {diff_section_html}

                <!-- Markets & Commodities (Narrative + Gold/Silver) -->
                <div style="margin-bottom: 22px; padding: 14px 16px; background: rgba(0, 180, 216, 0.04); border: 1px solid rgba(0, 180, 216, 0.2); border-radius: 8px;">
                    <div style="font-size: 11px; color: #00b4d8; text-transform: uppercase; font-weight: 700; letter-spacing: 0.8px; margin-bottom: 6px;">📈 Markets & Commodities (Why They Moved)</div>
                    <div style="font-size: 13px; color: #e6edf3; line-height: 1.4; margin-bottom: 8px;">{market.get('summary', 'Market data compiled.')}</div>
                    <div style="display: flex; flex-wrap: wrap;">
                        {market_cards_html}
                    </div>
                </div>

                <!-- Chennai Commute & Weather -->
                <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 8px; padding: 12px 16px; margin-bottom: 22px;">
                    <div style="font-size: 11px; color: #8892b0; text-transform: uppercase; font-weight: 700; letter-spacing: 0.8px; margin-bottom: 4px;">🌤 Chennai Commute & Weather</div>
                    <div style="font-size: 12px; color: #ccd6f6; line-height: 1.4;">{weather.get('summary', 'Weather data nominal.')}</div>
                </div>

                <!-- Dynamic Categorized Sections -->
                <div>
                    {sections_html}
                </div>

                <!-- Footer -->
                <div style="border-top: 1px solid rgba(255,255,255,0.08); padding-top: 14px; text-align: center; font-size: 11px; color: #55627a;">
                    FRIDAY 2.0 • Filtered for Keertivaas • All timings in IST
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
            "stories": ranked_stories[:8],
            "timestamp": get_ist_now().isoformat()
        }

        briefing_data["html_content"] = cls.format_html_briefing(briefing_data)
        return briefing_data
