"""
FRIDAY 2.0 - User Profile Management
"""

import json
from typing import Dict, Any, List
from friday.memory.db import get_db_connection
from friday.config import (
    USER_NAME, USER_LOCATION, TIMEZONE_NAME,
    WATCHLIST_INDIA, WATCHLIST_US, WATCHLIST_AI_TECH,
    get_ist_now
)

class UserProfile:
    """Manages Keertivaas's profile, interests, and watchlists."""

    @classmethod
    def get_profile(cls) -> Dict[str, Any]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user_profile WHERE id = 1")
        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                "name": row["name"],
                "location": row["location"],
                "timezone": row["timezone"],
                "interests": json.loads(row["interests_json"]),
                "watchlists": json.loads(row["watchlists_json"]),
                "updated_at": row["updated_at"]
            }

        # Initialize defaults if not existing
        default_interests = [
            "Artificial Intelligence", "LLMs & Open Source", "AI Agents",
            "Indian Financial Markets (NSE/BSE)", "US Tech Stocks",
            "Tamil Nadu & Chennai Governance/Infrastructure", "Global Geopolitics",
            "Software Engineering & Developer Tools", "Chennai Weather & Commute"
        ]
        default_watchlists = {
            "india": WATCHLIST_INDIA,
            "us": WATCHLIST_US,
            "ai_tech": WATCHLIST_AI_TECH
        }
        cls.save_profile(
            name=USER_NAME,
            location=USER_LOCATION,
            timezone=TIMEZONE_NAME,
            interests=default_interests,
            watchlists=default_watchlists
        )
        return {
            "name": USER_NAME,
            "location": USER_LOCATION,
            "timezone": TIMEZONE_NAME,
            "interests": default_interests,
            "watchlists": default_watchlists,
            "updated_at": get_ist_now().isoformat()
        }

    @classmethod
    def save_profile(cls, name: str, location: str, timezone: str, interests: List[str], watchlists: Dict[str, Any]):
        conn = get_db_connection()
        cursor = conn.cursor()
        now = get_ist_now().isoformat()
        cursor.execute("""
            INSERT INTO user_profile (id, name, location, timezone, interests_json, watchlists_json, updated_at)
            VALUES (1, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name=excluded.name,
                location=excluded.location,
                timezone=excluded.timezone,
                interests_json=excluded.interests_json,
                watchlists_json=excluded.watchlists_json,
                updated_at=excluded.updated_at
        """, (name, location, timezone, json.dumps(interests), json.dumps(watchlists), now))
        conn.commit()
        conn.close()
