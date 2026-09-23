"""
FRIDAY 2.0 - System State & Briefing Persistence
"""

import json
from typing import Dict, Any, List, Optional
from friday.memory.db import get_db_connection
from friday.config import get_ist_now

class SystemStateManager:
    """Manages system state, briefing records, and difference detection."""

    @staticmethod
    def get_state(key: str, default: Any = None) -> Any:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM system_state WHERE key = ?", (key,))
        row = cursor.fetchone()
        conn.close()
        if row:
            try:
                return json.loads(row["value"])
            except Exception:
                return row["value"]
        return default

    @staticmethod
    def set_state(key: str, value: Any):
        conn = get_db_connection()
        cursor = conn.cursor()
        now = get_ist_now().isoformat()
        val_str = json.dumps(value) if not isinstance(value, str) else value
        cursor.execute("""
            INSERT INTO system_state (key, value, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET
                value=excluded.value,
                updated_at=excluded.updated_at
        """, (key, val_str, now))
        conn.commit()
        conn.close()

    @staticmethod
    def save_briefing(
        briefing_id: str,
        b_type: str,
        title: str,
        summary: str,
        content: Dict[str, Any],
        html_content: str = "",
        status: str = "completed",
        error: Optional[str] = None
    ):
        conn = get_db_connection()
        cursor = conn.cursor()
        now = get_ist_now().isoformat()
        cursor.execute("""
            INSERT INTO briefings (id, type, title, summary, content_json, html_content, status, created_at, completed_at, error)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                type=excluded.type,
                title=excluded.title,
                summary=excluded.summary,
                content_json=excluded.content_json,
                html_content=excluded.html_content,
                status=excluded.status,
                completed_at=excluded.completed_at,
                error=excluded.error
        """, (
            briefing_id,
            b_type,
            title,
            summary,
            json.dumps(content),
            html_content,
            status,
            now,
            now if status == "completed" else None,
            error
        ))

        # Update last briefing state
        if status == "completed":
            if b_type == "morning":
                cursor.execute("""
                    INSERT INTO system_state (key, value, updated_at)
                    VALUES ('last_morning_briefing_id', ?, ?)
                    ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at
                """, (briefing_id, now))
            elif b_type == "evening":
                cursor.execute("""
                    INSERT INTO system_state (key, value, updated_at)
                    VALUES ('last_evening_briefing_id', ?, ?)
                    ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at
                """, (briefing_id, now))

        conn.commit()
        conn.close()

    @staticmethod
    def get_briefing(briefing_id: str) -> Optional[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM briefings WHERE id = ?", (briefing_id,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            return None
        return {
            "id": row["id"],
            "type": row["type"],
            "title": row["title"],
            "summary": row["summary"],
            "content": json.loads(row["content_json"]) if row["content_json"] else {},
            "html_content": row["html_content"],
            "email_sent": bool(row["email_sent"]),
            "status": row["status"],
            "created_at": row["created_at"],
            "completed_at": row["completed_at"],
            "error": row["error"]
        }

    @staticmethod
    def get_last_briefing(b_type: Optional[str] = None) -> Optional[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        if b_type:
            cursor.execute("SELECT * FROM briefings WHERE type = ? AND status = 'completed' ORDER BY created_at DESC LIMIT 1", (b_type,))
        else:
            cursor.execute("SELECT * FROM briefings WHERE status = 'completed' ORDER BY created_at DESC LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        if not row:
            return None
        return {
            "id": row["id"],
            "type": row["type"],
            "title": row["title"],
            "summary": row["summary"],
            "content": json.loads(row["content_json"]) if row["content_json"] else {},
            "html_content": row["html_content"],
            "email_sent": bool(row["email_sent"]),
            "status": row["status"],
            "created_at": row["created_at"],
            "completed_at": row["completed_at"],
            "error": row["error"]
        }

    @staticmethod
    def list_briefings(limit: int = 20) -> List[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, type, title, summary, email_sent, status, created_at FROM briefings ORDER BY created_at DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def record_job(job_name: str, status: str, details: str = "", error: Optional[str] = None) -> int:
        conn = get_db_connection()
        cursor = conn.cursor()
        now = get_ist_now().isoformat()
        cursor.execute("""
            INSERT INTO job_logs (job_name, started_at, completed_at, status, details, error)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (job_name, now, now, status, details, error))
        job_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return job_id

    @staticmethod
    def get_job_history(limit: int = 15) -> List[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM job_logs ORDER BY id DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]
