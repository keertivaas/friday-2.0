"""
FRIDAY 2.0 - API Server & Cloud Run Entrypoint
Flask REST API routing requests to Agent Orchestrator and serving the Web HUD.
"""

import os
import logging
from flask import Flask, request, jsonify, render_template_string, send_from_directory, render_template
from pathlib import Path

from friday.config import PORT, HOST, DEBUG, USER_NAME, get_ist_now
from friday.agents.orchestrator import AgentOrchestrator
from friday.agents.weather_agent import WeatherAgent
from friday.agents.market_agent import MarketAgent
from friday.agents.research_agent import ResearchAgent
from friday.memory.state import SystemStateManager
from friday.memory.profile import UserProfile
from friday.outputs.voice_engine import VoiceEngine
from friday.scheduler.runner import SchedulerRunner

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("FRIDAY.API")

# Setup Web directory paths
WEB_DIR = Path(__file__).resolve().parent / "web"
TEMPLATE_DIR = WEB_DIR / "templates"
STATIC_DIR = WEB_DIR / "static"

app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR),
    static_url_path="/static"
)

# Start background scheduler
SchedulerRunner.start()

# --- WEB DASHBOARD ---

@app.route("/", methods=["GET"])
def index():
    """Serves the main Futuristic Cyber-HUD Dashboard."""
    profile = UserProfile.get_profile()
    last_morning = SystemStateManager.get_last_briefing("morning")
    last_evening = SystemStateManager.get_last_briefing("evening")
    briefings_list = SystemStateManager.list_briefings(limit=10)
    job_logs = SystemStateManager.get_job_history(limit=8)

    return render_template(
        "index.html",
        user_name=profile.get("name", USER_NAME),
        location=profile.get("location", "Chennai, Tamil Nadu"),
        last_morning=last_morning,
        last_evening=last_evening,
        briefings=briefings_list,
        job_logs=job_logs,
        now_ist=get_ist_now().strftime("%A, %d %B %Y | %I:%M %p IST")
    )

# --- CORE CONVERSATIONAL & VOICE API ---

@app.route("/api/chat", methods=["POST"])
def api_chat():
    """Conversational text endpoint."""
    data = request.get_json(silent=True) or {}
    query = data.get("query", data.get("message", "")).strip()

    if not query:
        return jsonify({"error": "Empty query provided"}), 400

    try:
        result = AgentOrchestrator.process_query(query)
        # Optional local voice response if requested
        if data.get("speak_locally"):
            VoiceEngine.speak_async(result.get("speech_text", result.get("response", "")))
        return jsonify(result)
    except Exception as e:
        logger.error(f"Chat processing error: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500

@app.route("/api/voice", methods=["POST"])
def api_voice():
    """Voice endpoint accepting transcribed text or audio metadata."""
    data = request.get_json(silent=True) or {}
    transcript = data.get("transcript", data.get("query", "")).strip()

    if not transcript:
        return jsonify({"error": "No voice transcript received"}), 400

    try:
        result = AgentOrchestrator.process_query(transcript)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Voice processing error: {e}")
        return jsonify({"error": str(e)}), 500

# --- SCHEDULED BRIEFING ENDPOINTS (Cloud Scheduler & Local) ---

@app.route("/jobs/morning-brief", methods=["POST"])
@app.route("/api/jobs/morning", methods=["POST"])
def trigger_morning_brief():
    """Wakes FRIDAY to compile and dispatch the 09:00 IST Morning Briefing."""
    logger.info("Received Morning Briefing execution request.")
    try:
        brief = AgentOrchestrator.run_morning_brief()
        return jsonify({
            "status": "success",
            "job": "morning_brief",
            "briefing_id": brief["id"],
            "title": brief["title"],
            "summary": brief["summary"]
        })
    except Exception as e:
        logger.error(f"Failed to execute morning brief: {e}")
        return jsonify({"status": "failed", "error": str(e)}), 500

@app.route("/jobs/evening-brief", methods=["POST"])
@app.route("/api/jobs/evening", methods=["POST"])
def trigger_evening_brief():
    """Wakes FRIDAY to compile and dispatch the 19:00 IST Evening Briefing with Difference Detection."""
    logger.info("Received Evening Briefing execution request.")
    try:
        brief = AgentOrchestrator.run_evening_brief()
        return jsonify({
            "status": "success",
            "job": "evening_brief",
            "briefing_id": brief["id"],
            "title": brief["title"],
            "summary": brief["summary"],
            "diff": brief.get("diff", {})
        })
    except Exception as e:
        logger.error(f"Failed to execute evening brief: {e}")
        return jsonify({"status": "failed", "error": str(e)}), 500

# --- RESEARCH ENDPOINT ---

@app.route("/api/research", methods=["POST"])
def api_research():
    """Deep investigative research endpoint."""
    data = request.get_json(silent=True) or {}
    topic = data.get("topic", data.get("query", "")).strip()
    if not topic:
        return jsonify({"error": "Topic required for deep research"}), 400

    try:
        result = ResearchAgent.investigate(topic)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Research agent error: {e}")
        return jsonify({"error": str(e)}), 500

# --- TELEMETRY & DATA ENDPOINTS ---

@app.route("/api/telemetry/weather", methods=["GET"])
def api_weather():
    """Returns real-time Chennai weather telemetry."""
    return jsonify(WeatherAgent.get_current_conditions())

@app.route("/api/telemetry/market", methods=["GET"])
def api_market():
    """Returns real-time Indian & US watchlist quotes."""
    return jsonify(MarketAgent.get_overview())

@app.route("/api/briefings", methods=["GET"])
def api_list_briefings():
    """Lists history of briefings."""
    limit = int(request.args.get("limit", 20))
    return jsonify(SystemStateManager.list_briefings(limit=limit))

@app.route("/api/briefings/<briefing_id>", methods=["GET"])
def api_get_briefing(briefing_id):
    """Fetches details for a specific briefing."""
    briefing = SystemStateManager.get_briefing(briefing_id)
    if not briefing:
        return jsonify({"error": "Briefing not found"}), 404
    return jsonify(briefing)

@app.route("/api/state", methods=["GET"])
def api_system_state():
    """Returns user profile, active watchlists, and system state."""
    profile = UserProfile.get_profile()
    return jsonify({
        "profile": profile,
        "ist_time": get_ist_now().isoformat(),
        "last_morning": SystemStateManager.get_state("last_morning_briefing_id"),
        "last_evening": SystemStateManager.get_state("last_evening_briefing_id")
    })

def create_app():
    return app

if __name__ == "__main__":
    logger.info(f"Starting FRIDAY 2.0 on {HOST}:{PORT}")
    app.run(host=HOST, port=PORT, debug=DEBUG)
