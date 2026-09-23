"""
FRIDAY 2.0 - Server Launcher
Starts the Flask server and background scheduler.
"""

from friday.app import app
from friday.config import HOST, PORT, DEBUG

if __name__ == "__main__":
    print("\n" + "="*60)
    print("   FRIDAY 2.0 — PERSONAL INTELLIGENCE SYSTEM")
    print("   Status: ONLINE")
    print(f"   Dashboard: http://localhost:{PORT}")
    print("="*60 + "\n")
    app.run(host=HOST, port=PORT, debug=DEBUG)
