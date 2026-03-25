"""SQLite persistence for ideas (T002+). No imports from tests."""

from __future__ import annotations

import json
import sqlite3
from typing import Any


def init_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ideas (
            idea_id TEXT PRIMARY KEY,
            raw_input TEXT NOT NULL,
            normalized_json TEXT,
            status TEXT NOT NULL CHECK (status IN ('inbox', 'normalized'))
        )
        """
    )
    conn.commit()


def insert_idea(
    conn: sqlite3.Connection,
    *,
    idea_id: str,
    raw_input: str,
    normalized_obj: dict[str, Any] | None = None,
    row_status: str = "inbox",
) -> None:
    if row_status not in ("inbox", "normalized"):
        raise ValueError("row_status must be 'inbox' or 'normalized'")
    if normalized_obj is None:
        if row_status != "inbox":
            raise ValueError("normalized_json is required when status is not inbox")
        payload: str | None = None
    else:
        payload = json.dumps(normalized_obj)
    conn.execute(
        """
        INSERT INTO ideas (idea_id, raw_input, normalized_json, status)
        VALUES (?, ?, ?, ?)
        """,
        (idea_id, raw_input, payload, row_status),
    )
    conn.commit()


def fetch_idea(conn: sqlite3.Connection, idea_id: str) -> dict[str, Any] | None:
    cur = conn.execute(
        "SELECT idea_id, raw_input, normalized_json, status FROM ideas WHERE idea_id = ?",
        (idea_id,),
    )
    row = cur.fetchone()
    if row is None:
        return None
    return {
        "idea_id": row[0],
        "raw_input": row[1],
        "normalized_json": row[2],
        "status": row[3],
    }


def reverse_normalized_to_inbox(_conn: sqlite3.Connection, _idea_id: str) -> None:
    """Explicit gate: v0 rejects pipeline rollback without a documented admin path."""
    raise ValueError(
        "reverse transition normalized → inbox is not allowed without an explicit gate"
    )
