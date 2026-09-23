"""
FRIDAY 2.0 - Weather Agent
Specialized agent for Chennai weather, rain tracking, and commute advisories.
"""

from typing import Dict, Any
from friday.tools.weather import WeatherTool

class WeatherAgent:
    """Handles weather monitoring, forecasts, and commute conditions."""

    @staticmethod
    def get_current_conditions() -> Dict[str, Any]:
        """Returns full structured weather telemetry."""
        return WeatherTool.get_weather()

    @classmethod
    def answer_query(cls, query: str) -> str:
        """Answers natural language questions about weather."""
        weather = cls.get_current_conditions()
        if not weather.get("available"):
            return "Weather telemetry is currently unavailable from the sensor network."

        temp = weather["temperature"]
        feels_like = weather["feels_like"]
        cond = weather["condition"]
        rain_prob = weather["rain_prob_today"]
        advisory = weather["advisory"]

        query_lower = query.lower()
        if "rain" in query_lower or "umbrella" in query_lower:
            return f"In Chennai today, rain probability is {rain_prob}%. {advisory}"
        elif "commute" in query_lower or "traffic" in query_lower:
            return f"Commute conditions in Chennai: {cond}, {temp}°C (feels like {feels_like}°C). {advisory}"

        return weather["summary"]
