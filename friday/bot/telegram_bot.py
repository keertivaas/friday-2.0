"""
FRIDAY 2.0 - Interactive Telegram Bot Interface
Provides two-way conversational access to FRIDAY via Telegram.
Uses long-polling via standard HTTPS requests (zero open ports or public URLs required).
"""

import time
import logging
import requests
from typing import Dict, Any, Optional
from friday.config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, USER_NAME, get_ist_now
from friday.agents.orchestrator import AgentOrchestrator
from friday.memory.state import SystemStateManager
from friday.tools.weather import WeatherTool
from friday.tools.market import MarketTool

logger = logging.getLogger(__name__)

class TelegramBot:
    """Manages two-way messaging between Keertivaas and FRIDAY 2.0 on Telegram."""

    def __init__(self, token: Optional[str] = None):
        self.token = token or TELEGRAM_BOT_TOKEN
        self.base_url = f"https://api.telegram.org/bot{self.token}" if self.token else ""
        self.last_update_id = 0

    def is_configured(self) -> bool:
        """Returns True if bot token is provided."""
        return bool(self.token and len(self.token) > 15)

    def send_message(self, chat_id: str, text: str, parse_mode: str = "HTML") -> bool:
        """Dispatches an HTML/Markdown formatted message to the user."""
        if not self.is_configured():
            logger.warning("Telegram Bot token not configured. Message not sent.")
            return False

        url = f"{self.base_url}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": True
        }
        try:
            res = requests.post(url, json=payload, timeout=10)
            return res.status_code == 200
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")
            return False

    def handle_command(self, text: str, chat_id: str) -> str:
        """Dispatches commands and natural language queries to FRIDAY's agent network."""
        cleaned = text.strip()
        cmd = cleaned.lower()

        if cmd in ("/start", "/help"):
            return (
                f"🤖 <b>FRIDAY 2.0 — Executive Intelligence Assistant</b>\n\n"
                f"Greetings {USER_NAME}. Standing by in autonomous cloud mode.\n\n"
                f"<b>Available Commands:</b>\n"
                f"• /brief — Latest executive morning/evening brief\n"
                f"• /hero — 'One Thing You Should Know' + 3-Model Voting consensus\n"
                f"• /market — Live Gold, Silver, NIFTY 50 & US Tech overview\n"
                f"• /weather — Chennai conditions & commute advisory\n"
                f"• /status — Cloud runner health & database telemetry\n\n"
                f"<i>Or ask me anything directly (e.g. 'Summarize today's AI research').</i>"
            )

        elif cmd.startswith("/hero") or "one thing" in cmd:
            history = SystemStateManager.get_briefing_history(limit=1)
            if history:
                latest = history[0]
                one_thing = latest.get("one_thing_to_know", {})
                voting = one_thing.get("voting", {})
                voting_str = f"\n🗳️ <b>3-Model Consensus:</b> {voting.get('breakdown', 'Evaluated')}" if voting else ""
                return (
                    f"⭐ <b>ONE THING YOU SHOULD KNOW TODAY</b>\n\n"
                    f"<b>{one_thing.get('title', 'N/A')}</b>\n\n"
                    f"{one_thing.get('summary', '')}\n\n"
                    f"💡 <b>Why it matters:</b> {one_thing.get('why_it_matters', '')}"
                    f"{voting_str}\n\n"
                    f"🔗 <a href='{one_thing.get('url', '#')}'>Read Article</a>"
                )
            return "No briefings generated yet today."

        elif cmd.startswith("/market") or "market" in cmd or "gold" in cmd or "silver" in cmd:
            overview = MarketTool.get_market_overview()
            return f"📊 <b>Markets & Commodities Update</b>\n\n{overview.get('summary')}"

        elif cmd.startswith("/weather") or "weather" in cmd:
            w = WeatherTool.get_weather()
            return (
                f"🌤️ <b>Chennai Weather Telemetry</b>\n\n"
                f"<b>Condition:</b> {w.get('condition')}\n"
                f"<b>Temperature:</b> {w.get('temperature')}°C (Feels like {w.get('apparent_temp')}°C)\n"
                f"<b>Humidity:</b> {w.get('humidity')}%\n\n"
                f"🚗 <b>Commute Advisory:</b> {w.get('advisory')}"
            )

        elif cmd.startswith("/status"):
            history = SystemStateManager.get_briefing_history(limit=5)
            ist_time = get_ist_now().strftime("%Y-%m-%d %H:%M:%S IST")
            return (
                f"🟢 <b>System Status: Operational</b>\n\n"
                f"• Time: {ist_time}\n"
                f"• Briefings Archived: {len(history)}\n"
                f"• Target Recipient: {USER_NAME}\n"
                f"• Multi-Provider AI: Groq 70B, Cerebras, HF & 3-Model Voting Committee active."
            )

        elif cmd.startswith("/brief"):
            history = SystemStateManager.get_briefing_history(limit=1)
            if history:
                latest = history[0]
                return f"📋 <b>Latest Briefing ({latest.get('type', '').capitalize()})</b>\n\n{latest.get('summary')}"
            return "No previous briefing found in local database."

        else:
            # Route freeform natural language query through AgentOrchestrator
            res = AgentOrchestrator.process_query(cleaned)
            return res.get("response", "Intelligence processed.")

    def poll_once(self) -> int:
        """Polls Telegram updates once and processes incoming messages."""
        if not self.is_configured():
            return 0

        url = f"{self.base_url}/getUpdates"
        params = {"offset": self.last_update_id + 1, "timeout": 2}
        try:
            res = requests.get(url, params=params, timeout=5)
            if res.status_code == 200:
                updates = res.json().get("result", [])
                for u in updates:
                    self.last_update_id = u["update_id"]
                    msg = u.get("message", {})
                    chat_id = str(msg.get("chat", {}).get("id", ""))
                    text = msg.get("text", "")
                    if chat_id and text:
                        reply = self.handle_command(text, chat_id)
                        self.send_message(chat_id, reply)
                return len(updates)
        except Exception as e:
            logger.debug(f"Telegram polling error: {e}")
        return 0

    def start_polling_loop(self, poll_interval: int = 3):
        """Runs continuous polling loop for local or background usage."""
        if not self.is_configured():
            print("[WARN] Telegram Bot Token not configured in .env. Exiting bot loop.")
            return

        print(f"[*] FRIDAY 2.0 Telegram Bot active. Listening for updates...")
        while True:
            try:
                self.poll_once()
                time.sleep(poll_interval)
            except KeyboardInterrupt:
                print("\n[!] Telegram Bot stopped.")
                break
            except Exception as e:
                logger.error(f"Error in Telegram loop: {e}")
                time.sleep(poll_interval)

if __name__ == "__main__":
    bot = TelegramBot()
    bot.start_polling_loop()
