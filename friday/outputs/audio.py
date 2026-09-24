"""
FRIDAY 2.0 - Neural Voice & Audio Briefing Engine
Generates 2-3 minute executive podcast MP3s of morning and evening briefings
using Microsoft Edge Neural TTS (100% Free, Unlimited, Zero API Key required).
"""

import os
import asyncio
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from friday.config import AUDIO_DIR, EDGE_TTS_VOICE, USER_NAME, get_ist_now
from friday.outputs.voice_engine import VoiceEngine

logger = logging.getLogger(__name__)

class AudioBriefingEngine:
    """Produces studio-quality neural audio podcast briefings."""

    @classmethod
    def generate_podcast_script(cls, briefing: Dict[str, Any]) -> str:
        """Translates structured briefing into a natural spoken executive script."""
        b_type = briefing.get("type", "morning").capitalize()
        now_str = get_ist_now().strftime("%A, %B %d")

        script_parts = []
        if b_type == "Morning":
            script_parts.append(
                f"Good morning {USER_NAME}. This is FRIDAY with your executive audio briefing for {now_str}."
            )
        else:
            script_parts.append(
                f"Good evening {USER_NAME}. Here is your intraday difference summary for {now_str}."
            )

        # Weather & Commute Telemetry
        weather = briefing.get("weather", {})
        if weather and weather.get("available"):
            script_parts.append(
                f"In Chennai, current temperature is {int(weather.get('temperature', 30))} degrees Celsius "
                f"with {weather.get('condition', 'clear skies')}. {weather.get('advisory', '')}"
            )

        # Markets & Macro
        market = briefing.get("market", {})
        if market and market.get("summary"):
            script_parts.append(f"In the markets: {market.get('summary')}")

        # The One Thing You Should Know (Hero Card)
        one_thing = briefing.get("one_thing_to_know")
        if one_thing:
            script_parts.append(
                f"The one thing you should know today: {one_thing.get('title')}. "
                f"Why it matters: {one_thing.get('why_it_matters', '')}"
            )

        # High-priority section highlights (AI, Engineering, India)
        sections = briefing.get("sections", {})
        for cat in ("ai", "engineering", "india", "mtech"):
            if cat in sections and sections[cat]:
                top_item = sections[cat][0]
                script_parts.append(
                    f"In {cat.upper()}: {top_item.get('title')}. {top_item.get('why_it_matters', '')}"
                )

        script_parts.append("That concludes your executive brief. Have a focused and productive day. FRIDAY standing by.")
        return " ".join(script_parts)

    @classmethod
    async def _render_edge_tts(cls, text: str, output_path: str, voice: str = EDGE_TTS_VOICE) -> bool:
        """Asynchronously renders text using edge-tts."""
        try:
            import edge_tts
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(output_path)
            return True
        except Exception as e:
            logger.warning(f"Edge-TTS synthesis error: {e}")
            return False

    @classmethod
    def generate_briefing_audio(
        cls,
        briefing: Dict[str, Any],
        voice: Optional[str] = None,
        custom_filename: Optional[str] = None
    ) -> Optional[str]:
        """
        Synthesizes the briefing into an MP3 audio file.
        Returns the absolute filepath to the generated MP3.
        """
        AUDIO_DIR.mkdir(parents=True, exist_ok=True)
        chosen_voice = voice or EDGE_TTS_VOICE

        b_id = briefing.get("id", f"brief_{get_ist_now().strftime('%Y%m%d_%H%M%S')}")
        filename = custom_filename or f"{b_id}.mp3"
        output_file = AUDIO_DIR / filename
        latest_file = AUDIO_DIR / f"{briefing.get('type', 'brief')}_latest.mp3"

        script = cls.generate_podcast_script(briefing)

        # Attempt 1: Microsoft Edge Neural TTS
        try:
            success = asyncio.run(cls._render_edge_tts(script, str(output_file), chosen_voice))
            if success and output_file.exists():
                logger.info(f"Neural audio briefing generated at: {output_file}")
                # Create 'latest' symlink/copy for easy web streaming
                try:
                    with open(output_file, "rb") as src, open(latest_file, "wb") as dst:
                        dst.write(src.read())
                except Exception:
                    pass
                return str(output_file)
        except Exception as e:
            logger.warning(f"Async Edge-TTS failed: {e}")

        # Attempt 2: Local pyttsx3 fallback
        fallback_file = AUDIO_DIR / f"{b_id}.wav"
        if VoiceEngine.save_to_file(script, str(fallback_file)):
            logger.info(f"Fallback audio briefing generated at: {fallback_file}")
            return str(fallback_file)

        return None
