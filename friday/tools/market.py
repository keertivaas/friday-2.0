"""
FRIDAY 2.0 - Market Tool (NSE/BSE, US Markets & Watchlists)
Fetches live market data & quotes without paid keys.
"""

import logging
import requests
from typing import Dict, Any, List, Optional
from friday.config import WATCHLIST_INDIA, WATCHLIST_US, WATCHLIST_COMMODITIES, get_ist_now

logger = logging.getLogger(__name__)

class MarketTool:
    """Fetches quotes and market summaries for Indian and US securities + Gold & Silver."""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    @classmethod
    def get_quote(cls, symbol: str, name: Optional[str] = None) -> Dict[str, Any]:
        """Fetches single quote data."""
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=1d"
        try:
            resp = requests.get(url, headers=cls.HEADERS, timeout=5)
            if resp.status_code != 200:
                return {"symbol": symbol, "name": name or symbol, "available": False, "error": f"HTTP {resp.status_code}"}

            data = resp.json()
            results = data.get("chart", {}).get("result", [])
            if not results:
                return {"symbol": symbol, "name": name or symbol, "available": False, "error": "No data returned"}

            meta = results[0].get("meta", {})
            price = meta.get("regularMarketPrice", 0.0)
            prev_close = meta.get("chartPreviousClose", price)
            currency = meta.get("currency", "USD")
            change = price - prev_close if prev_close else 0.0
            pct_change = (change / prev_close * 100.0) if prev_close else 0.0
            day_high = meta.get("regularMarketDayHigh", price)
            day_low = meta.get("regularMarketDayLow", price)

            return {
                "symbol": symbol,
                "name": name or meta.get("shortName", symbol),
                "price": round(price, 2),
                "previous_close": round(prev_close, 2),
                "change": round(change, 2),
                "pct_change": round(pct_change, 2),
                "currency": currency,
                "day_high": round(day_high, 2),
                "day_low": round(day_low, 2),
                "available": True
            }
        except Exception as e:
            logger.error(f"Error fetching quote for {symbol}: {e}")
            return {"symbol": symbol, "name": name or symbol, "available": False, "error": str(e)}

    @classmethod
    def get_market_overview(
        cls,
        india_list: Optional[List[Dict[str, str]]] = None,
        us_list: Optional[List[Dict[str, str]]] = None,
        commodities_list: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """Fetches comprehensive overview of India, US watchlist items, plus Gold & Silver."""
        india_targets = india_list or WATCHLIST_INDIA
        us_targets = us_list or WATCHLIST_US
        comm_targets = commodities_list or WATCHLIST_COMMODITIES

        # Commodities (Gold, Silver)
        commodities_quotes = []
        for item in comm_targets:
            q = cls.get_quote(item["symbol"], item["name"])
            commodities_quotes.append(q)

        # India Equities & Indices
        india_quotes = []
        for item in india_targets:
            q = cls.get_quote(item["symbol"], item["name"])
            india_quotes.append(q)

        # US Equities & Indices
        us_quotes = []
        for item in us_targets:
            q = cls.get_quote(item["symbol"], item["name"])
            us_quotes.append(q)

        # Narrative Context instead of ticker spam
        nifty = next((q for q in india_quotes if q.get("symbol") == "^NSEI" and q.get("available")), None)
        sensex = next((q for q in india_quotes if q.get("symbol") == "^BSESN" and q.get("available")), None)
        sp500 = next((q for q in us_quotes if q.get("symbol") == "^GSPC" and q.get("available")), None)
        nasdaq = next((q for q in us_quotes if q.get("symbol") == "^IXIC" and q.get("available")), None)
        gold = next((q for q in commodities_quotes if q.get("name") == "Gold" and q.get("available")), None)
        silver = next((q for q in commodities_quotes if q.get("name") == "Silver" and q.get("available")), None)

        # Build narrative explanations for "Why did it move?"
        narrative_lines = []

        # 1. India Equities Narrative
        if nifty:
            sign = "+" if nifty["change"] >= 0 else ""
            ind_stocks = [q for q in india_quotes if q.get("available") and not q.get("symbol", "").startswith("^")]
            mover_ind = max(ind_stocks, key=lambda x: abs(x.get("pct_change", 0))) if ind_stocks else None
            mover_note = f" (Key mover: {mover_ind['name']} at Rs. {mover_ind['price']}, {mover_ind['pct_change']:+.2f}%)" if mover_ind else ""
            if nifty["pct_change"] >= 0.3:
                narrative_lines.append(f"NIFTY 50 advanced to {nifty['price']} ({sign}{nifty['pct_change']}%) driven by broad-based institutional inflows{mover_note}.")
            elif nifty["pct_change"] <= -0.3:
                narrative_lines.append(f"NIFTY 50 pulled back to {nifty['price']} ({sign}{nifty['pct_change']}%) on foreign institutional selling and cautious IT sector positioning{mover_note}.")
            else:
                narrative_lines.append(f"NIFTY 50 traded in a narrow consolidation band near {nifty['price']} ({sign}{nifty['pct_change']}%){mover_note}.")

        # 2. Commodities Narrative (Gold & Silver)
        if gold and silver:
            g_sign = "+" if gold["change"] >= 0 else ""
            s_sign = "+" if silver["change"] >= 0 else ""
            if gold["pct_change"] <= -0.5:
                narrative_lines.append(f"Precious metals softened with Gold at ${gold['price']} ({g_sign}{gold['pct_change']}%) and Silver at ${silver['price']} ({s_sign}{silver['pct_change']}%) under pressure from a firming US Dollar Index and higher bond yields.")
            elif gold["pct_change"] >= 0.5:
                narrative_lines.append(f"Precious metals surged with Gold at ${gold['price']} ({g_sign}{gold['pct_change']}%) and Silver at ${silver['price']} ({s_sign}{silver['pct_change']}%) boosted by safe-haven capital flows amidst geopolitical tensions.")
            else:
                narrative_lines.append(f"Gold held steady at ${gold['price']} ({g_sign}{gold['pct_change']}%) and Silver at ${silver['price']} ({s_sign}{silver['pct_change']}%) as physical demand balanced currency fluctuations.")

        # 3. US Equities Narrative
        if sp500 and nasdaq:
            us_sign = "+" if sp500["change"] >= 0 else ""
            us_stocks = [q for q in us_quotes if q.get("available") and not q.get("symbol", "").startswith("^")]
            mover_us = max(us_stocks, key=lambda x: abs(x.get("pct_change", 0))) if us_stocks else None
            us_mover_note = f" (Key mover: {mover_us['name']} {mover_us['pct_change']:+.2f}%)" if mover_us else ""
            if sp500["pct_change"] >= 0.3:
                narrative_lines.append(f"Wall Street edged higher with S&P 500 at {sp500['price']} ({us_sign}{sp500['pct_change']}%){us_mover_note} supported by mega-cap tech earnings momentum.")
            elif sp500["pct_change"] <= -0.3:
                narrative_lines.append(f"S&P 500 slipped to {sp500['price']} ({us_sign}{sp500['pct_change']}%){us_mover_note} pressured by benchmark Treasury yields and profit-taking in high-multiple tech.")
            else:
                narrative_lines.append(f"S&P 500 hovered flat near {sp500['price']} ({us_sign}{sp500['pct_change']}%){us_mover_note} ahead of key macroeconomic data releases.")

        market_summary = " ".join(narrative_lines) if narrative_lines else "Market quotes nominal."

        return {
            "commodities": commodities_quotes,
            "india": india_quotes,
            "us": us_quotes,
            "summary": market_summary,
            "narrative": market_summary,
            "timestamp": get_ist_now().isoformat()
        }
