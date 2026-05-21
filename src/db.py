import sqlite3
import json
from datetime import datetime
from typing import Dict, Any, List, Optional

from src.config import DATABASE_DIR


DB_PATH = DATABASE_DIR / "careermate.db"


def get_connection() -> sqlite3.Connection:
    """
    Create a SQLite database connection.
    """
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """
    Initialize database tables if they do not exist.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            candidate_name TEXT,
            job_title TEXT,
            company TEXT,
            final_score REAL,
            score_label TEXT,
            resume_json TEXT,
            jd_json TEXT,
            match_result TEXT,
            score_result TEXT,
            recommendations TEXT,
            learning_roadmap TEXT,
            cover_letter TEXT
        )
        """
    )

    conn.commit()
    conn.close()


def save_analysis(
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any],
    match_result: Dict[str, Any],
    score_result: Dict[str, Any],
    recommendations: str = "",
    learning_roadmap: str = "",
    cover_letter: str = "",
    score_label: str = ""
) -> int:
    """
    Save one analysis result to SQLite.

    Returns:
        Inserted row ID.
    """
    init_db()

    candidate_name = resume_json.get("name", "")
    job_title = jd_json.get("job_title", "")
    company = jd_json.get("company", "")
    final_score = score_result.get("final_score", 0)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO analysis_history (
            created_at,
            candidate_name,
            job_title,
            company,
            final_score,
            score_label,
            resume_json,
            jd_json,
            match_result,
            score_result,
            recommendations,
            learning_roadmap,
            cover_letter
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            datetime.now().isoformat(timespec="seconds"),
            candidate_name,
            job_title,
            company,
            final_score,
            score_label,
            json.dumps(resume_json, ensure_ascii=False),
            json.dumps(jd_json, ensure_ascii=False),
            json.dumps(match_result, ensure_ascii=False),
            json.dumps(score_result, ensure_ascii=False),
            recommendations,
            learning_roadmap,
            cover_letter
        )
    )

    conn.commit()
    inserted_id = cursor.lastrowid
    conn.close()

    return inserted_id


def get_analysis_history(limit: int = 20) -> List[Dict[str, Any]]:
    """
    Get recent analysis history rows.
    """
    init_db()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            created_at,
            candidate_name,
            job_title,
            company,
            final_score,
            score_label
        FROM analysis_history
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,)
    )

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_analysis_by_id(analysis_id: int) -> Optional[Dict[str, Any]]:
    """
    Get full analysis record by ID.
    """
    init_db()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM analysis_history
        WHERE id = ?
        """,
        (analysis_id,)
    )

    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None

    data = dict(row)

    # Decode JSON fields
    for field in ["resume_json", "jd_json", "match_result", "score_result"]:
        if data.get(field):
            try:
                data[field] = json.loads(data[field])
            except json.JSONDecodeError:
                data[field] = {}

    return data


def delete_analysis(analysis_id: int) -> None:
    """
    Delete an analysis record by ID.
    """
    init_db()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM analysis_history
        WHERE id = ?
        """,
        (analysis_id,)
    )

    conn.commit()
    conn.close()