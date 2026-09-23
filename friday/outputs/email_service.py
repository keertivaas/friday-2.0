"""
FRIDAY 2.0 - Email Output Service
Dispatches responsive HTML briefings via SMTP or saves to SQLite Outbox.
"""

import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, Any, Optional

from friday.config import (
    SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS,
    NOTIFICATION_EMAIL, USER_NAME
)
from friday.memory.db import get_db_connection

logger = logging.getLogger(__name__)

class EmailService:
    """Manages email formatting, dispatch, and delivery state tracking."""

    @classmethod
    def send_briefing(cls, briefing: Dict[str, Any], recipient: Optional[str] = None) -> bool:
        """
        Sends HTML & plain text briefing email.
        If SMTP credentials are not configured, records delivery into local outbox log.
        """
        target_email = recipient or NOTIFICATION_EMAIL
        subject = briefing.get("title", f"FRIDAY Intelligence Briefing")
        html_content = briefing.get("html_content", "")
        summary = briefing.get("summary", "")

        # Plain text fallback
        plain_text = f"{subject}\n\n{summary}\n\nAccess full briefing on your FRIDAY Dashboard."

        if not SMTP_USER or not SMTP_PASS or not target_email:
            logger.info("SMTP credentials or recipient not configured. Storing in local Outbox.")
            cls._record_delivery(briefing.get("id", "unknown"), success=True, mode="local_outbox")
            return True

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"FRIDAY Intelligence <{SMTP_USER}>"
            msg["To"] = target_email

            part1 = MIMEText(plain_text, "plain")
            part2 = MIMEText(html_content, "html")

            msg.attach(part1)
            msg.attach(part2)

            with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_USER, SMTP_PASS)
                server.sendmail(SMTP_USER, target_email, msg.as_string())

            logger.info(f"Briefing email successfully sent to {target_email}")
            cls._record_delivery(briefing.get("id", "unknown"), success=True, mode="smtp")
            return True

        except Exception as e:
            logger.error(f"Failed to send briefing email via SMTP: {e}")
            cls._record_delivery(briefing.get("id", "unknown"), success=False, mode="smtp", error=str(e))
            return False

    @classmethod
    def _record_delivery(cls, briefing_id: str, success: bool, mode: str, error: Optional[str] = None):
        """Updates email delivery status in briefings table."""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            status_val = 1 if success else 0
            cursor.execute("""
                UPDATE briefings
                SET email_sent = ?
                WHERE id = ?
            """, (status_val, briefing_id))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Failed to update email delivery in DB: {e}")
