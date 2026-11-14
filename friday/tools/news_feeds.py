"""
FRIDAY 2.0 - News & RSS Tool
Fetches and standardizes live feeds across World, India, Tamil Nadu, AI, and Tech.
"""

import logging
import hashlib
import feedparser
from bs4 import BeautifulSoup
from typing import Dict, Any, List, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from friday.config import RSS_FEEDS, get_ist_now

import re
logger = logging.getLogger(__name__)

def clean_html(text: str) -> str:
    """Removes HTML tags and cleans excess whitespace."""
    if not text:
        return ""
    soup = BeautifulSoup(text, "html.parser")
    clean = soup.get_text(separator=" ")
    return " ".join(clean.split()).strip()

def clean_summary_text(text: str, category: str = "") -> str:
    """Strips feed metadata prefixes and formats a readable executive summary without mid-word cutting."""
    clean = clean_html(text)
    if not clean:
        return ""

    # Strip arXiv prefix noise like "arXiv:2609.25284v1 Announce Type: new Abstract: "
    if "abstract:" in clean.lower():
        parts = re.split(r"abstract:\s*", clean, flags=re.IGNORECASE)
        if len(parts) > 1 and len(parts[1].strip()) > 30:
            clean = parts[1].strip()

    clean = re.sub(r"^announce type:\s*\w+\s*", "", clean, flags=re.IGNORECASE).strip()

    # Smart truncate at sentence or word boundary without chopping words
    max_len = 340
    if len(clean) > max_len:
        truncated = clean[:max_len]
        last_period = truncated.rfind(". ")
        if last_period > 160:
            clean = truncated[:last_period + 1].strip()
        else:
            last_space = truncated.rfind(" ")
            if last_space > 0:
                clean = truncated[:last_space].strip() + "..."
            else:
                clean = truncated + "..."
    return clean

class NewsFeedTool:
    """Fetches and standardizes real-time news items from curated RSS feeds."""

    @staticmethod
    def _parse_single_feed(url: str, category: str) -> List[Dict[str, Any]]:
        items = []
        try:
            feed = feedparser.parse(url)
            feed_title = feed.feed.get("title", url.split("/")[2] if "//" in url else url)

            # Determine human-friendly source name
            source_name = feed_title
            if "bbc" in url.lower():
                source_name = "BBC News"
            elif "aljazeera" in url.lower():
                source_name = "Al Jazeera"
            elif "thehindu" in url.lower():
                source_name = "The Hindu"
            elif "indianexpress" in url.lower():
                source_name = "Indian Express"
            elif "livemint" in url.lower():
                source_name = "LiveMint"
            elif "timesofindia" in url.lower():
                source_name = "Times of India"
            elif "techcrunch" in url.lower():
                source_name = "TechCrunch"
            elif "venturebeat" in url.lower():
                source_name = "VentureBeat"
            elif "arstechnica" in url.lower():
                source_name = "Ars Technica"
            elif "theverge" in url.lower():
                source_name = "The Verge"
            elif "hnrss" in url.lower() or "ycombinator" in url.lower():
                source_name = "Hacker News"
            elif "arxiv" in url.lower():
                source_name = "arXiv AI / NLP"
            elif "github.blog" in url.lower():
                source_name = "GitHub Engineering"
            elif "ign" in url.lower():
                source_name = "IGN"

            for entry in feed.entries[:12]:
                title = clean_html(entry.get("title", ""))
                link = entry.get("link", "")
                raw_summary = entry.get("summary", entry.get("description", ""))
                summary = clean_summary_text(raw_summary, category=category)

                if not title or not link:
                    continue

                arxiv_id = ""
                if category == "mtech" or "arxiv" in url.lower() or "arxiv" in link.lower():
                    # Extract arXiv identifier (e.g. 2409.12345 or 2609.25284)
                    match_id = re.search(r"(\d{4}\.\d{4,5})", f"{title} {link} {raw_summary}")
                    if match_id:
                        arxiv_id = match_id.group(1)
                    # Clean title of arXiv trailer like "(arXiv:2609.25284v1 [cs.AI])"
                    title = re.sub(r"\s*\(arXiv:[^)]+\)\s*$", "", title).strip()

                # Generate content hash for duplicate detection
                hash_input = f"{title.lower()}:{link}"
                content_hash = hashlib.md5(hash_input.encode("utf-8")).hexdigest()

                pub_date = entry.get("published", entry.get("updated", ""))
                if not pub_date:
                    pub_date = get_ist_now().isoformat()

                item_dict = {
                    "id": content_hash,
                    "title": title,
                    "url": link,
                    "summary": summary if summary else title,
                    "source": source_name,
                    "category": category,
                    "published_at": pub_date,
                    "content_hash": content_hash
                }
                if arxiv_id:
                    item_dict["arxiv_id"] = arxiv_id
                items.append(item_dict)
        except Exception as e:
            logger.warning(f"Failed to fetch/parse feed {url}: {e}")

        return items

    @classmethod
    def fetch_category(cls, category: str, max_items: int = 15) -> List[Dict[str, Any]]:
        """Fetches all feeds for a single category in parallel."""
        urls = RSS_FEEDS.get(category, [])
        all_items = []

        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_url = {executor.submit(cls._parse_single_feed, url, category): url for url in urls}
            for future in as_completed(future_to_url):
                try:
                    feed_items = future.result()
                    all_items.extend(feed_items)
                except Exception as e:
                    logger.error(f"Error in feed thread: {e}")

        return all_items[:max_items]

    @classmethod
    def fetch_all_categories(cls) -> Dict[str, List[Dict[str, Any]]]:
        """Fetches news across all configured categories in parallel."""
        results = {}
        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_cat = {executor.submit(cls.fetch_category, cat, 15): cat for cat in RSS_FEEDS.keys()}
            for future in as_completed(future_to_cat):
                cat = future_to_cat[future]
                try:
                    results[cat] = future.result()
                except Exception as e:
                    logger.error(f"Error fetching category {cat}: {e}")
                    results[cat] = []

        return results
