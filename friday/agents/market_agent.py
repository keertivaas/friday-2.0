"""
FRIDAY 2.0 - Market Agent
Specialized agent for Indian and US equities, indices, and macro market telemetry.
"""

from typing import Dict, Any, Optional, List
from friday.tools.market import MarketTool
from friday.tools.web_search import WebSearchTool

class MarketAgent:
    """Handles financial market queries, quotes, and macro movements."""

    @staticmethod
    def get_overview(news_headlines: Optional[List[str]] = None, use_llm: bool = True) -> Dict[str, Any]:
        """Returns structured quotes and causal attribution for India, US, and commodities."""
        return MarketTool.get_market_overview(news_headlines=news_headlines, use_llm=use_llm)

    @classmethod
    def answer_query(cls, query: str) -> str:
        """Answers natural language market questions."""
        q_lower = query.lower()

        # Check for specific stocks or indices
        symbol_map = {
            "nifty": "^NSEI",
            "sensex": "^BSESN",
            "nvidia": "NVDA",
            "nvda": "NVDA",
            "apple": "AAPL",
            "google": "GOOGL",
            "alphabet": "GOOGL",
            "microsoft": "MSFT",
            "msft": "MSFT",
            "tesla": "TSLA",
            "tcs": "TCS.NS",
            "infosys": "INFY.NS",
            "infy": "INFY.NS",
            "reliance": "RELIANCE.NS",
            "hdfc": "HDFCBANK.NS",
            "s&p": "^GSPC",
            "nasdaq": "^IXIC",
            "gold": "GC=F",
            "silver": "SI=F"
        }

        matched_sym = None
        for key, sym in symbol_map.items():
            if key in q_lower:
                matched_sym = (key, sym)
                break

        if matched_sym:
            name, sym = matched_sym
            quote = MarketTool.get_quote(sym)
            if quote.get("available"):
                sign = "+" if quote["change"] >= 0 else ""
                return (
                    f"{quote['name']} ({sym}): {quote['currency']} {quote['price']} "
                    f"({sign}{quote['pct_change']}% | {sign}{quote['change']}). "
                    f"Day range: {quote['day_low']} - {quote['day_high']}."
                )

        # General "why did the market fall/rise?" query
        if any(w in q_lower for w in ["why", "fall", "drop", "crash", "rally", "gain", "surge"]):
            # Search recent market news
            search_res = WebSearchTool.search("Indian stock market fall rise reasons today", max_results=3)
            snippets = " ".join([r.get("snippet", "") for r in search_res if r.get("snippet")])

            overview = MarketTool.get_market_overview()
            summary = overview.get("summary", "")

            if snippets:
                return f"Market Telemetry: {summary}. Key drivers reported: {snippets[:350]}."
            return f"Market Telemetry: {summary}."

        overview = MarketTool.get_market_overview()
        return f"Current Market Telemetry: {overview.get('summary', 'Market data unavailable.')}"
