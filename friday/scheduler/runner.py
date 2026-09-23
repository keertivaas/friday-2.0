"""
FRIDAY 2.0 - Background Job Scheduler
Executes recurring intelligence jobs:
10:00 IST -> Morning Brief
19:00 IST -> Evening Brief
"""

import time
import logging
import threading
from typing import Optional
from datetime import datetime
from friday.config import get_ist_now, MORNING_BRIEF_TIME, EVENING_BRIEF_TIME
from friday.agents.orchestrator import AgentOrchestrator

logger = logging.getLogger(__name__)

class SchedulerRunner:
    """Background scheduler monitoring IST clock for 10:00 and 19:00 jobs."""

    _thread: Optional[threading.Thread] = None
    _running: bool = False
    _last_morning_run_date: str = ""
    _last_evening_run_date: str = ""

    @classmethod
    def _loop(cls):
        logger.info("FRIDAY scheduler thread activated (IST timezone).")
        while cls._running:
            try:
                now = get_ist_now()
                current_time_str = now.strftime("%H:%M")
                current_date_str = now.strftime("%Y-%m-%d")

                # Check Morning Brief (10:00 IST)
                if current_time_str == MORNING_BRIEF_TIME and cls._last_morning_run_date != current_date_str:
                    logger.info("Executing scheduled 10:00 IST Morning Briefing...")
                    cls._last_morning_run_date = current_date_str
                    try:
                        AgentOrchestrator.run_morning_brief()
                    except Exception as e:
                        logger.error(f"Error during scheduled morning brief: {e}")

                # Check Evening Brief (19:00 IST)
                if current_time_str == EVENING_BRIEF_TIME and cls._last_evening_run_date != current_date_str:
                    logger.info("Executing scheduled 19:00 IST Evening Briefing...")
                    cls._last_evening_run_date = current_date_str
                    try:
                        AgentOrchestrator.run_evening_brief()
                    except Exception as e:
                        logger.error(f"Error during scheduled evening brief: {e}")

            except Exception as e:
                logger.error(f"Scheduler loop error: {e}")

            # Sleep 30 seconds between checks
            time.sleep(30)

    @classmethod
    def start(cls):
        """Starts the scheduler in a background thread."""
        if cls._thread and cls._thread.is_alive():
            return
        cls._running = True
        cls._thread = threading.Thread(target=cls._loop, daemon=True, name="FridayScheduler")
        cls._thread.start()
        logger.info("FRIDAY Scheduler started.")

    @classmethod
    def stop(cls):
        """Stops the scheduler."""
        cls._running = False
