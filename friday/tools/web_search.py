"""
FRIDAY 2.0 - Web Search Tool
Multi-engine web search supporting DuckDuckGo and Wikipedia knowledge retrieval.
"""

import logging
import urllib.parse
import urllib.request
import json
from typing import Dict, Any, List
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

class WebSearchTool:
    """Performs live web searches and knowledge extraction."""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    @classmethod
    def search_duckduckgo(cls, query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """Searches DuckDuckGo Lite for current web results."""
        results = []
        try:
            post_data = urllib.parse.urlencode({"q": query}).encode("utf-8")
            req = urllib.request.Request("https://lite.duckduckgo.com/lite/", data=post_data, headers=cls.HEADERS)
            html = urllib.request.urlopen(req, timeout=6).read().decode("utf-8", errors="ignore")
            soup = BeautifulSoup(html, "html.parser")

            rows = soup.find_all("tr")
            current_item = {}

            for tr in rows:
                link = tr.find("a", class_="result-link")
                if link:
                    title = link.get_text().strip()
                    href = link.get("href", "")
                    current_item = {"title": title, "url": href, "snippet": "", "source": "Web Search"}

                snippet_td = tr.find("td", class_="result-snippet")
                if snippet_td and current_item:
                    current_item["snippet"] = snippet_td.get_text().strip()
                    results.append(current_item)
                    current_item = {}
                    if len(results) >= max_results:
                        break

        except Exception as e:
            logger.warning(f"DuckDuckGo search error: {e}")

        return results

    @classmethod
    def search_wikipedia(cls, query: str, max_results: int = 3) -> List[Dict[str, str]]:
        """Queries Wikipedia API for factual entity data."""
        results = []
        try:
            params = urllib.parse.urlencode({
                "action": "query",
                "list": "search",
                "srsearch": query,
                "format": "json",
                "srlimit": max_results
            })
            url = f"https://en.wikipedia.org/w/api.php?{params}"
            req = urllib.request.Request(url, headers={"User-Agent": "FridayAI/2.0 (assistant@keertivaas.local)"})
            res = urllib.request.urlopen(req, timeout=5)
            data = json.loads(res.read().decode("utf-8"))

            for item in data.get("query", {}).get("search", []):
                title = item.get("title", "")
                raw_snippet = item.get("snippet", "")
                clean_snippet = BeautifulSoup(raw_snippet, "html.parser").get_text()
                page_url = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
                results.append({
                    "title": title,
                    "url": page_url,
                    "snippet": clean_snippet,
                    "source": "Wikipedia"
                })
        except Exception as e:
            logger.warning(f"Wikipedia search error: {e}")

        return results

    @classmethod
    def search(cls, query: str, max_results: int = 6) -> List[Dict[str, str]]:
        """Unified search combining DuckDuckGo and Wikipedia."""
        web_res = cls.search_duckduckgo(query, max_results=max_results)
        if len(web_res) < 3:
            wiki_res = cls.search_wikipedia(query, max_results=2)
            web_res.extend(wiki_res)
        return web_res[:max_results]
