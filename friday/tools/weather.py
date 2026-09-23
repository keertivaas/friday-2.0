"""
FRIDAY 2.0 - Weather Tool (Chennai & Local Area)
Uses Open-Meteo API (Free, no API key required).
"""

import logging
import requests
from typing import Dict, Any, Optional
from friday.config import USER_LOCATION, USER_LATITUDE, USER_LONGITUDE

logger = logging.getLogger(__name__)

# WMO Weather interpretation codes
WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm with lightning",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail"
}

class WeatherTool:
    """Fetches real-time weather and commute forecasts for Chennai."""

    @staticmethod
    def get_weather(lat: float = USER_LATITUDE, lon: float = USER_LONGITUDE, location_name: str = USER_LOCATION) -> Dict[str, Any]:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,weather_code,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
            "timezone": "Asia/Kolkata"
        }

        try:
            resp = requests.get(url, params=params, timeout=6)
            if resp.status_code != 200:
                logger.warning(f"Weather API returned status code {resp.status_code}")
                return {
                    "available": False,
                    "location": location_name,
                    "error": f"HTTP status {resp.status_code}",
                    "summary": "Weather data currently unavailable."
                }

            data = resp.json()
            current = data.get("current", {})
            daily = data.get("daily", {})

            w_code = current.get("weather_code", 0)
            condition = WMO_CODES.get(w_code, "Fair")
            temp = current.get("temperature_2m", 0.0)
            feels_like = current.get("apparent_temperature", temp)
            humidity = current.get("relative_humidity_2m", 0)
            wind_speed = current.get("wind_speed_10m", 0.0)
            rain_now = current.get("rain", 0.0)

            # Daily stats for today
            rain_prob_today = 0
            if daily.get("precipitation_probability_max"):
                rain_prob_today = daily["precipitation_probability_max"][0]
            temp_max = daily.get("temperature_2m_max", [temp])[0]
            temp_min = daily.get("temperature_2m_min", [temp])[0]

            # Commute & warning advisory
            commute_notes = []
            if rain_now > 0.5 or rain_prob_today > 60:
                commute_notes.append("Carry an umbrella or rain gear; high chance of rain in Chennai today.")
            elif rain_prob_today > 30:
                commute_notes.append("Moderate chance of light passing showers.")
            else:
                commute_notes.append("No significant rain expected for your commute.")

            if feels_like >= 36:
                commute_notes.append("High heat index / humidity; stay hydrated during daytime travel.")

            advisory = " ".join(commute_notes)

            summary = (
                f"{location_name}: {condition}, {temp}°C (feels like {feels_like}°C). "
                f"High: {temp_max}°C, Low: {temp_min}°C, Rain chance: {rain_prob_today}%. {advisory}"
            )

            return {
                "available": True,
                "location": location_name,
                "condition": condition,
                "temperature": temp,
                "feels_like": feels_like,
                "humidity": humidity,
                "wind_speed": wind_speed,
                "rain_prob_today": rain_prob_today,
                "temp_max": temp_max,
                "temp_min": temp_min,
                "advisory": advisory,
                "summary": summary
            }

        except Exception as e:
            logger.error(f"Failed to fetch weather: {e}")
            return {
                "available": False,
                "location": location_name,
                "error": str(e),
                "summary": "Weather data currently unavailable."
            }
