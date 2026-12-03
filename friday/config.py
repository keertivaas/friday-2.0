"""
FRIDAY 2.0 - Configuration Module
"""

import os
from pathlib import Path
from datetime import datetime
import pytz

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
AUDIO_DIR = DATA_DIR / "audio"
AUDIO_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "friday.db"

# Load .env file if present
ENV_PATH = BASE_DIR / ".env"
if ENV_PATH.exists():
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

# User Profile
USER_NAME = os.getenv("USER_NAME", "Keertivaas")
USER_LOCATION = os.getenv("USER_LOCATION", "Chennai, Tamil Nadu")
USER_LATITUDE = float(os.getenv("USER_LATITUDE", "13.0827"))
USER_LONGITUDE = float(os.getenv("USER_LONGITUDE", "80.2707"))
TIMEZONE_NAME = os.getenv("USER_TIMEZONE", "Asia/Kolkata")
TIMEZONE = pytz.timezone(TIMEZONE_NAME)

def get_ist_now() -> datetime:
    """Returns the current datetime in IST."""
    return datetime.now(TIMEZONE)

# Server & Deployment
PORT = int(os.getenv("PORT", "5000"))
HOST = os.getenv("HOST", "0.0.0.0")
DEBUG = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")

# Multi-Provider Inference (Groq / Cerebras / Gemini / Hugging Face / Local)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_FALLBACK_MODEL = os.getenv("GROQ_FALLBACK_MODEL", "llama-3.3-70b-versatile")
GROQ_FAST_MODEL = os.getenv("GROQ_FAST_MODEL", "llama-3.1-8b-instant")

CEREBRAS_API_KEY = os.getenv("CEREBRAS_API_KEY", "")
CEREBRAS_MODEL = os.getenv("CEREBRAS_MODEL", "gpt-oss-120b")
CEREBRAS_FALLBACK_MODEL = os.getenv("CEREBRAS_FALLBACK_MODEL", "qwen-3.8-27b")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
GEMINI_FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite")

HF_TOKEN = os.getenv("HF_TOKEN", "")
HF_MODEL = os.getenv("HF_MODEL", "Qwen/Qwen3-32B")
HF_API_URL = "https://router.huggingface.co/v1/chat/completions"
HF_FALLBACK_MODELS = [
    "meta-llama/Llama-3.3-70B-Instruct",
    "Qwen/Qwen2.5-72B-Instruct",
    "Qwen/Qwen2.5-7B-Instruct"
]

# Telegram Bot Interface
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Voice / TTS Output (Edge-TTS High Fidelity Neural Audio)
EDGE_TTS_VOICE = os.getenv("EDGE_TTS_VOICE", "en-US-GuyNeural")

# Email / Notification
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
NOTIFICATION_EMAIL = os.getenv("NOTIFICATION_EMAIL", "")

# Scheduled Times (IST 24-hr format)
MORNING_BRIEF_TIME = "10:00"  # 10:00 AM IST
EVENING_BRIEF_TIME = "19:00"  # 07:00 PM IST

# Watchlists
WATCHLIST_COMMODITIES = [
    {"symbol": "GC=F", "name": "Gold", "market": "Commodities"},
    {"symbol": "SI=F", "name": "Silver", "market": "Commodities"},
]

WATCHLIST_INDIA = [
    {"symbol": "^NSEI", "name": "NIFTY 50", "market": "India"},
    {"symbol": "^BSESN", "name": "SENSEX", "market": "India"},
    {"symbol": "TCS.NS", "name": "TCS", "market": "India"},
    {"symbol": "INFY.NS", "name": "Infosys", "market": "India"},
    {"symbol": "RELIANCE.NS", "name": "Reliance", "market": "India"},
    {"symbol": "HDFCBANK.NS", "name": "HDFC Bank", "market": "India"},
]

WATCHLIST_US = [
    {"symbol": "^GSPC", "name": "S&P 500", "market": "US"},
    {"symbol": "^IXIC", "name": "NASDAQ", "market": "US"},
    {"symbol": "NVDA", "name": "NVIDIA", "market": "US"},
    {"symbol": "GOOGL", "name": "Alphabet (Google)", "market": "US"},
    {"symbol": "MSFT", "name": "Microsoft", "market": "US"},
    {"symbol": "AAPL", "name": "Apple", "market": "US"},
    {"symbol": "TSLA", "name": "Tesla", "market": "US"},
]

WATCHLIST_AI_TECH = [
    "OpenAI", "Anthropic", "Google DeepMind", "Meta AI",
    "NVIDIA", "xAI", "Hugging Face", "Mistral AI", "DeepSeek",
    "Open Source LLMs", "AI Agents", "Coding Agents", "Local Inference"
]

# RSS Feed Sources
RSS_FEEDS = {
    "world": [
        "http://feeds.bbci.co.uk/news/world/rss.xml",
        "https://www.thehindu.com/news/international/feeder/default.rss",
        "https://www.aljazeera.com/xml/rss/all.xml"
    ],
    "india": [
        "https://www.thehindu.com/news/national/feeder/default.rss",
        "https://indianexpress.com/section/india/feed/",
        "https://www.livemint.com/rss/news"
    ],
    "tamil_nadu": [
        "https://www.thehindu.com/news/national/tamil-nadu/feeder/default.rss",
        "https://www.thehindu.com/news/cities/chennai/feeder/default.rss",
        "https://timesofindia.indiatimes.com/rssfeeds/2950623.cms" # Chennai
    ],
    "ai": [
        "https://techcrunch.com/category/artificial-intelligence/feed/",
        "https://venturebeat.com/category/ai/feed/",
        "https://hnrss.org/frontpage?q=AI+OR+LLM+OR+GPT+OR+agent"
    ],
    "tech": [
        "https://feeds.arstechnica.com/arstechnica/index",
        "https://www.theverge.com/rss/index.xml",
        "https://news.ycombinator.com/rss"
    ],
    "engineering": [
        "https://hnrss.org/frontpage?q=React+OR+Next.js+OR+TypeScript+OR+Vite+OR+Turbopack",
        "https://github.blog/feed/",
        "https://hnrss.org/frontpage?q=coding+agent+OR+Claude+Code+OR+Cursor+OR+SWE-bench+OR+Copilot",
        "https://hnrss.org/frontpage?q=frontend+OR+web+performance+OR+architecture"
    ],
    "mtech": [
        "https://rss.arxiv.org/rss/cs.AI",
        "https://rss.arxiv.org/rss/cs.CL"
    ],
    "wildcard": [
        "https://feeds.feedburner.com/ign/all",
        "https://www.theverge.com/games/rss/index.xml"
    ]
}
