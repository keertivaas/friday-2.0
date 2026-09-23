"""
FRIDAY 2.0 - Briefing Synthesizer
Generates structured Morning Briefs, extracts "Why it matters", and separates facts from claims.
"""

from typing import Dict, Any, List
from datetime import datetime
from friday.config import USER_NAME, get_ist_now
from friday.llm.client import LLMClient
from friday.llm.prompts import MORNING_BRIEF_PROMPT

class BriefingSynthesizer:
    """Synthesizes tool outputs, rankings, and intelligence into executive briefs."""

    @classmethod
    def generate_why_it_matters(cls, story: Dict[str, Any]) -> str:
        """Determines the specific impact and takeaway for Keertivaas."""
        cat = story.get("category", "")
        title = story.get("title", "").lower()
        summary = story.get("summary", "").lower()

        if cat == "ai":
            if any(k in title or k in summary for k in ["open source", "weights", "llama", "deepseek", "qwen"]):
                return "Expands high-performance open-weight ecosystem; directly viable for local or serverless deployment."
            elif any(k in title or k in summary for k in ["agent", "agents", "reasoning", "benchmark"]):
                return "Signals evolution in autonomous execution architectures; relevant to agentic workflows."
            elif any(k in title or k in summary for k in ["nvidia", "chip", "hardware", "datacenter"]):
                return "Directly impacts AI compute pricing, availability, and hardware sector valuations."
            return "Key progression in generative AI capabilities affecting tooling and production architectures."

        elif cat == "tech":
            if any(k in title or k in summary for k in ["security", "zero-day", "vulnerability", "breach"]):
                return "Security alert: check infrastructure exposures and apply vendor mitigations."
            return "Infrastructure and developer tooling evolution relevant to current tech stack decisions."

        elif cat in ("india", "tamil_nadu"):
            if "chennai" in title or "chennai" in summary or "tamil nadu" in title:
                return "Direct regional relevance: local infrastructure, urban governance, or state policy shift."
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
        stories = briefing_data.get("stories", [])
        diff_data = briefing_data.get("diff", {})

        # Market ticker cards
        market_cards_html = ""
        for m in market.get("india", [])[:4] + market.get("us", [])[:4]:
            if not m.get("available"):
                continue
            color = "#00e676" if m.get("change", 0) >= 0 else "#ff5252"
            sign = "+" if m.get("change", 0) >= 0 else ""
            market_cards_html += f"""
            <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 8px 12px; margin: 4px; display: inline-block; min-width: 140px;">
                <div style="font-size: 11px; color: #8892b0; text-transform: uppercase;">{m.get('name', m.get('symbol'))}</div>
                <div style="font-size: 15px; font-weight: bold; color: #f8f9fa;">{m.get('price')}</div>
                <div style="font-size: 11px; color: {color}; font-weight: 600;">{sign}{m.get('pct_change')}% ({sign}{m.get('change')})</div>
            </div>
            """

        # Stories list HTML
        stories_html = ""
        for idx, s in enumerate(stories, 1):
            category_badge = s.get("category", "news").upper().replace("_", " ")
            verified_badge = '<span style="background: #00e67622; color: #00e676; border: 1px solid #00e67655; border-radius: 4px; padding: 2px 6px; font-size: 10px; margin-left: 6px;">VERIFIED</span>' if s.get("is_cross_verified") else ""
            why_it_matters = s.get("why_it_matters") or cls.generate_why_it_matters(s)

            sources_links = []
            for src in s.get("sources", []):
                s_name = src.get("name", "Source")
                s_url = src.get("url", "#")
                sources_links.append(f'<a href="{s_url}" target="_blank" style="color: #64ffda; text-decoration: none;">{s_name}</a>')
            sources_str = ", ".join(sources_links) if sources_links else s.get("primary_source", "News Source")

            stories_html += f"""
            <div style="margin-bottom: 20px; padding: 16px; background: rgba(255,255,255,0.02); border-left: 3px solid #64ffda; border-radius: 0 8px 8px 0; border-top: 1px solid rgba(255,255,255,0.05); border-right: 1px solid rgba(255,255,255,0.05); border-bottom: 1px solid rgba(255,255,255,0.05);">
                <div style="display: flex; align-items: center; margin-bottom: 6px;">
                    <span style="background: #0070f322; color: #00b4d8; border: 1px solid #00b4d855; border-radius: 4px; padding: 2px 6px; font-size: 10px; font-weight: 600;">{category_badge}</span>
                    {verified_badge}
                </div>
                <h3 style="margin: 6px 0 8px 0; font-size: 16px; color: #ccd6f6; line-height: 1.4;">
                    <a href="{s.get('url', '#')}" target="_blank" style="color: #ccd6f6; text-decoration: none;">{s.get('title')}</a>
                </h3>
                <p style="margin: 0 0 10px 0; font-size: 13px; color: #8892b0; line-height: 1.5;">{s.get('summary')}</p>
                <div style="background: rgba(100, 255, 218, 0.05); border-left: 2px solid #64ffda; padding: 8px 12px; margin-bottom: 8px; border-radius: 0 4px 4px 0;">
                    <strong style="color: #64ffda; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px;">Why It Matters:</strong>
                    <div style="color: #a8b2d1; font-size: 12px; margin-top: 2px;">{why_it_matters}</div>
                </div>
                <div style="font-size: 11px; color: #55627a;">
                    Sources: {sources_str}
                </div>
            </div>
            """

        diff_section_html = ""
        if diff_data:
            diff_section_html = f"""
            <div style="background: rgba(255, 171, 0, 0.05); border: 1px solid rgba(255, 171, 0, 0.2); border-radius: 8px; padding: 16px; margin-bottom: 24px;">
                <h3 style="margin: 0 0 10px 0; color: #ffab00; font-size: 14px; text-transform: uppercase; letter-spacing: 1px;">⚡ Difference Detection (Since 09:00 IST)</h3>
                <p style="margin: 0; font-size: 13px; color: #e0e0e0; line-height: 1.5;">{diff_data.get('summary', 'Intraday developments analyzed.')}</p>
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
        <body style="margin: 0; padding: 24px; background: #0a192f; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #f8f9fa;">
            <div style="max-width: 680px; margin: 0 auto; background: #0d1b2a; border: 1px solid rgba(100, 255, 218, 0.2); border-radius: 12px; padding: 28px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);">
                <!-- Header -->
                <div style="border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 18px; margin-bottom: 22px;">
                    <div style="display: flex; justify-content: space-between; align-items: baseline;">
                        <h1 style="margin: 0; font-size: 24px; color: #64ffda; letter-spacing: 1.5px; font-weight: 800;">FRIDAY 2.0</h1>
                        <span style="font-size: 11px; color: #8892b0; text-transform: uppercase; letter-spacing: 1px;">Executive Intelligence</span>
                    </div>
                    <div style="font-size: 13px; color: #ccd6f6; margin-top: 4px;">{title} for <strong>{USER_NAME}</strong></div>
                    <div style="font-size: 11px; color: #55627a; margin-top: 2px;">{date_str}</div>
                </div>

                <!-- Difference Section if Evening -->
                {diff_section_html}

                <!-- Weather Card -->
                <div style="background: rgba(0, 180, 216, 0.06); border: 1px solid rgba(0, 180, 216, 0.2); border-radius: 8px; padding: 14px 16px; margin-bottom: 22px;">
                    <div style="font-size: 11px; color: #00b4d8; text-transform: uppercase; font-weight: 700; letter-spacing: 0.8px; margin-bottom: 4px;">🌤 Chennai Commute & Weather Telemetry</div>
                    <div style="font-size: 13px; color: #e0e6ed; line-height: 1.4;">{weather.get('summary', 'Weather data unavailable.')}</div>
                </div>

                <!-- Market Tickers -->
                <div style="margin-bottom: 24px;">
                    <div style="font-size: 11px; color: #8892b0; text-transform: uppercase; font-weight: 700; letter-spacing: 0.8px; margin-bottom: 8px;">📈 Market Telemetry</div>
                    <div style="display: flex; flex-wrap: wrap;">
                        {market_cards_html}
                    </div>
                </div>

                <!-- Priority Briefings -->
                <div style="margin-bottom: 20px;">
                    <div style="font-size: 12px; color: #64ffda; text-transform: uppercase; font-weight: 700; letter-spacing: 1px; margin-bottom: 14px;">🎯 Key Prioritized Developments</div>
                    {stories_html}
                </div>

                <!-- Footer -->
                <div style="border-top: 1px solid rgba(255,255,255,0.08); padding-top: 14px; text-align: center; font-size: 11px; color: #55627a;">
                    FRIDAY 2.0 • Autonomous Personal Intelligence • Prepared for {USER_NAME}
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
        top_stories: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Assembles and synthesizes the full morning briefing."""
        date_str = get_ist_now().strftime("%Y-%m-%d")
        briefing_id = f"morning_{date_str}"

        # Ensure each story has 'why_it_matters'
        for s in top_stories:
            if not s.get("why_it_matters"):
                s["why_it_matters"] = cls.generate_why_it_matters(s)

        # Generate summary
        market_sum = market.get("summary", "Markets steady.")
        weather_sum = weather.get("summary", "Chennai weather normal.")
        top_headline = top_stories[0].get("title", "") if top_stories else "Normal overnight developments"

        summary = f"Morning briefing for {USER_NAME}. Lead story: {top_headline}. {market_sum} {weather.get('advisory', '')}"

        briefing_data = {
            "id": briefing_id,
            "type": "morning",
            "title": f"Morning Executive Brief — {get_ist_now().strftime('%d %b %Y')}",
            "summary": summary,
            "weather": weather,
            "market": market,
            "stories": top_stories,
            "timestamp": get_ist_now().isoformat()
        }

        # Render HTML
        briefing_data["html_content"] = cls.format_html_briefing(briefing_data)

        return briefing_data
