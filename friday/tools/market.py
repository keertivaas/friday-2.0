"""
FRIDAY 2.0 - Market Tool (NSE/BSE, US Markets & Watchlists)
Fetches live market data & quotes without paid keys.
"""

import logging
import requests
import re
from typing import Dict, Any, List, Optional
from friday.config import WATCHLIST_INDIA, WATCHLIST_US, WATCHLIST_COMMODITIES, get_ist_now

logger = logging.getLogger(__name__)

class CausalAttributionEngine:
    """
    Correlates asset price movements with macroeconomic catalysts,
    sector rotation dynamics, and corporate triggers to generate
    high-conviction causal explanations ('Why It Moved') without ticker spam.
    """

    @classmethod
    def attribute(
        cls,
        commodities: List[Dict[str, Any]],
        india_quotes: List[Dict[str, Any]],
        us_quotes: List[Dict[str, Any]],
        news_headlines: Optional[List[str]] = None,
        use_llm: bool = True
    ) -> Dict[str, Any]:
        """Synthesizes causal explanations for asset movements using sector correlations and LLM reasoning."""
        headlines = news_headlines or []
        nifty = next((q for q in india_quotes if q.get("symbol") == "^NSEI" and q.get("available")), None)
        sp500 = next((q for q in us_quotes if q.get("symbol") == "^GSPC" and q.get("available")), None)
        nasdaq = next((q for q in us_quotes if q.get("symbol") == "^IXIC" and q.get("available")), None)
        gold = next((q for q in commodities if q.get("name") == "Gold" and q.get("available")), None)
        silver = next((q for q in commodities if q.get("name") == "Silver" and q.get("available")), None)

        ind_stocks = [q for q in india_quotes if q.get("available") and not q.get("symbol", "").startswith("^")]
        us_stocks = [q for q in us_quotes if q.get("available") and not q.get("symbol", "").startswith("^")]

        mover_ind = max(ind_stocks, key=lambda x: abs(x.get("pct_change", 0))) if ind_stocks else None
        mover_us = max(us_stocks, key=lambda x: abs(x.get("pct_change", 0))) if us_stocks else None

        # 1. Detect Watchlist Corporate Actions & Triggers from Headlines
        corporate_triggers = []
        target_tickers = ["tcs", "infosys", "infy", "reliance", "hdfc", "nvidia", "nvda", "apple", "microsoft", "tesla", "google", "alphabet"]
        trigger_keywords = ["profit", "revenue", "earnings", "results", "dividend", "acquisition", "contract", "guidance", "probe", "order"]
        for hl in headlines:
            hl_lower = hl.lower()
            matched_ticker = next((t for t in target_tickers if re.search(rf"\b{t}\b", hl_lower)), None)
            if matched_ticker and any(re.search(rf"\b{kw}\b", hl_lower) for kw in trigger_keywords):
                corporate_triggers.append({
                    "ticker": matched_ticker.upper(),
                    "headline": hl.strip()
                })

        # 2. Check for LLM-powered dynamic causal synthesis
        llm_narrative = (
            cls._try_llm_causal_synthesis(
                nifty, sp500, gold, silver, mover_ind, mover_us, headlines, corporate_triggers
            )
            if use_llm
            else None
        )
        if llm_narrative:
            narrative_text = llm_narrative
        else:
            # Deterministic Sector & Macro Correlation Fallback
            narrative_lines = []

            # India Equities Causal Synthesis
            if nifty:
                sign = "+" if nifty["change"] >= 0 else ""
                mover_note = f" (Key mover: {mover_ind['name']} at Rs. {mover_ind['price']}, {mover_ind['pct_change']:+.2f}%)" if mover_ind else ""
                it_stocks = [s for s in ind_stocks if s.get("symbol") in ("TCS.NS", "INFY.NS")]
                it_down = any(s.get("pct_change", 0) <= -0.5 for s in it_stocks)

                if nifty["pct_change"] <= -0.3:
                    if it_down:
                        narrative_lines.append(f"NIFTY 50 slipped to {nifty['price']} ({sign}{nifty['pct_change']}%) pressured by IT sector de-rating following cautious global tech spend expectations{mover_note}.")
                    else:
                        narrative_lines.append(f"NIFTY 50 pulled back to {nifty['price']} ({sign}{nifty['pct_change']}%) on foreign institutional portfolio rebalancing and cautious macro positioning{mover_note}.")
                elif nifty["pct_change"] >= 0.3:
                    narrative_lines.append(f"NIFTY 50 advanced to {nifty['price']} ({sign}{nifty['pct_change']}%) driven by persistent domestic institutional inflows and heavyweight support{mover_note}.")
                else:
                    narrative_lines.append(f"NIFTY 50 consolidated in a narrow band near {nifty['price']} ({sign}{nifty['pct_change']}%){mover_note} ahead of macro catalyst clarity.")

            # Precious Metals Causal Synthesis (Gold & Silver)
            if gold and silver:
                g_sign = "+" if gold["change"] >= 0 else ""
                s_sign = "+" if silver["change"] >= 0 else ""
                if gold["pct_change"] >= 0.5:
                    narrative_lines.append(f"Precious metals surged with Gold at ${gold['price']} ({g_sign}{gold['pct_change']}%) and Silver at ${silver['price']} ({s_sign}{silver['pct_change']}%) on geopolitical safe-haven demand and central bank reserve diversification.")
                elif gold["pct_change"] <= -0.5:
                    narrative_lines.append(f"Precious metals softened with Gold at ${gold['price']} ({g_sign}{gold['pct_change']}%) and Silver at ${silver['price']} ({s_sign}{silver['pct_change']}%) under pressure from US Dollar Index resilience and elevated Treasury yield benchmarks.")
                else:
                    narrative_lines.append(f"Gold held steady at ${gold['price']} ({g_sign}{gold['pct_change']}%) and Silver at ${silver['price']} ({s_sign}{silver['pct_change']}%) as physical demand balanced currency fluctuations.")

            # US Equities Causal Synthesis
            if sp500:
                us_sign = "+" if sp500["change"] >= 0 else ""
                us_mover_note = f" (Key mover: {mover_us['name']} {mover_us['pct_change']:+.2f}%)" if mover_us else ""
                if sp500["pct_change"] >= 0.3:
                    narrative_lines.append(f"Wall Street edged higher with S&P 500 at {sp500['price']} ({us_sign}{sp500['pct_change']}%){us_mover_note} supported by mega-cap tech earnings momentum and enterprise AI compute capex.")
                elif sp500["pct_change"] <= -0.3:
                    narrative_lines.append(f"S&P 500 slipped to {sp500['price']} ({us_sign}{sp500['pct_change']}%){us_mover_note} pressured by benchmark Treasury yields and profit-taking in high-multiple tech.")
                else:
                    narrative_lines.append(f"S&P 500 hovered flat near {sp500['price']} ({us_sign}{sp500['pct_change']}%){us_mover_note} ahead of key macroeconomic data releases.")

            if corporate_triggers:
                trig_summary = "; ".join([f"{ct['ticker']}: {ct['headline']}" for ct in corporate_triggers[:2]])
                narrative_lines.append(f"Corporate triggers: {trig_summary}.")

            narrative_text = " ".join(narrative_lines) if narrative_lines else "Market quotes nominal."

        # Structured Causal Breakdown
        causal_breakdown = []
        if nifty:
            causal_breakdown.append({
                "symbol": "^NSEI",
                "name": "NIFTY 50",
                "pct_change": nifty.get("pct_change", 0.0),
                "catalyst": "FII flows & IT sector positioning" if nifty.get("pct_change", 0) < 0 else "DII institutional liquidity"
            })
        if gold:
            causal_breakdown.append({
                "symbol": "GC=F",
                "name": "Gold",
                "pct_change": gold.get("pct_change", 0.0),
                "catalyst": "Geopolitical risk premium / USD Treasury yield correlation"
            })
        if sp500:
            causal_breakdown.append({
                "symbol": "^GSPC",
                "name": "S&P 500",
                "pct_change": sp500.get("pct_change", 0.0),
                "catalyst": "Mega-cap tech capex & Treasury yield benchmark pressure"
            })

        return {
            "narrative": narrative_text,
            "corporate_triggers": corporate_triggers,
            "causal_breakdown": causal_breakdown
        }

    @classmethod
    def _try_llm_causal_synthesis(
        cls,
        nifty: Optional[Dict[str, Any]],
        sp500: Optional[Dict[str, Any]],
        gold: Optional[Dict[str, Any]],
        silver: Optional[Dict[str, Any]],
        mover_ind: Optional[Dict[str, Any]],
        mover_us: Optional[Dict[str, Any]],
        headlines: List[str],
        corporate_triggers: List[Dict[str, Any]]
    ) -> Optional[str]:
        """Attempts full-tier LLM causal inference if any live API provider (Groq/Cerebras/Gemini/HF) is available."""
        try:
            from friday.llm.client import LLMClient
            if not LLMClient.has_live_provider():
                return None

            data_points = []
            if nifty:
                data_points.append(f"NIFTY 50: {nifty.get('price')} ({nifty.get('pct_change'):+.2f}%)")
            if gold and silver:
                data_points.append(f"Gold: ${gold.get('price')} ({gold.get('pct_change'):+.2f}%), Silver: ${silver.get('price')} ({silver.get('pct_change'):+.2f}%)")
            if sp500:
                data_points.append(f"S&P 500: {sp500.get('price')} ({sp500.get('pct_change'):+.2f}%)")
            if mover_ind:
                data_points.append(f"Top India Mover: {mover_ind['name']} ({mover_ind.get('pct_change'):+.2f}%)")
            if mover_us:
                data_points.append(f"Top US Mover: {mover_us['name']} ({mover_us.get('pct_change'):+.2f}%)")

            if not data_points:
                return None

            # Prioritize macro/market/corporate headlines over unrelated categories
            market_kws = (
                "nifty", "sensex", "rbi", "fed", "rate", "inflation", "yield", "gold", "silver",
                "fii", "dii", "rupee", "dollar", "tariff", "crude", "oil", "earnings", "profit",
                "revenue", "nasdaq", "s&p", "nvidia", "tcs", "infosys", "reliance", "hdfc", "market", "stock"
            )
            relevant_hls = [h for h in headlines if any(k in h.lower() for k in market_kws)]
            selected_hls = relevant_hls[:8] if relevant_hls else headlines[:5]
            hl_str = "\n".join(f"- {h}" for h in selected_hls) if selected_hls else "No direct macro headlines passed."

            trig_str = "; ".join(f"{ct['ticker']}: {ct['headline']}" for ct in corporate_triggers[:3]) if corporate_triggers else "None"
            data_str = " | ".join(data_points)

            prompt = (
                "You are FRIDAY's Senior Equity & Macro Strategist. Synthesize a sharp, factual 2-3 sentence causal explanation "
                "('Why It Moved') for Keertivaas.\n"
                "Rules:\n"
                "1. Ground every price/percentage strictly in the Market Data below — never invent numbers.\n"
                "2. Connect moves to concrete macro or headline catalysts (Fed/RBI rates, Treasury yields, FII/DII flows, IT spend, safe-haven demand, tech capex).\n"
                "3. Avoid ticker spam and generic filler.\n\n"
                f"Market Data: {data_str}\n"
                f"Corporate Triggers: {trig_str}\n"
                f"Relevant Headlines:\n{hl_str}\n\n"
                'Return strictly a JSON object: {"narrative": "<2-3 sentence causal summary>"}'
            )

            json_res = LLMClient.generate_json(prompt, max_tokens=450)
            if json_res and isinstance(json_res.get("narrative"), str) and len(json_res["narrative"].strip()) > 40:
                return json_res["narrative"].strip()

            raw_res = LLMClient.generate_raw(prompt, max_tokens=450)
            if raw_res and len(raw_res.strip()) > 40:
                return raw_res.strip()
        except Exception as e:
            logger.debug(f"LLM causal synthesis skipped: {e}")
        return None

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
        commodities_list: Optional[List[Dict[str, str]]] = None,
        news_headlines: Optional[List[str]] = None,
        use_llm: bool = True
    ) -> Dict[str, Any]:
        """Fetches comprehensive overview of India, US watchlist items, plus Gold & Silver with Causal Attribution."""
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

        # Causal Attribution Engine ('Why It Moved' & Corporate Triggers)
        causal_res = CausalAttributionEngine.attribute(
            commodities=commodities_quotes,
            india_quotes=india_quotes,
            us_quotes=us_quotes,
            news_headlines=news_headlines,
            use_llm=use_llm
        )

        market_summary = causal_res.get("narrative", "Market quotes nominal.")

        return {
            "commodities": commodities_quotes,
            "india": india_quotes,
            "us": us_quotes,
            "summary": market_summary,
            "narrative": market_summary,
            "corporate_triggers": causal_res.get("corporate_triggers", []),
            "causal_breakdown": causal_res.get("causal_breakdown", []),
            "timestamp": get_ist_now().isoformat()
        }
