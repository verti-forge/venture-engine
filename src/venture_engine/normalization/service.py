"""Orchestrate: fetch row → normalizer → canonical validation → persist → advance status."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from venture_engine.idea_record_valid import assert_valid_idea_record
from venture_engine.ideas_repo import fetch_idea
from venture_engine.normalization.errors import NormalizationError
from venture_engine.normalization.normalizer import IdeaNormalizer


def run_normalization(
    conn: sqlite3.Connection,
    idea_id: str,
    normalizer: IdeaNormalizer,
) -> dict[str, Any]:
    """
    Preconditions: idea exists, status is inbox, normalized_json is NULL (capture not yet validated).

    On success: persists validated JSON and sets status to normalized.

    On validation failure: row unchanged; raises NormalizationError.

    Row identity outranks any idea_id returned by the normalizer.
    """
    row = fetch_idea(conn, idea_id)
    if row is None:
        raise NormalizationError("idea not found")
    if row["status"] != "inbox":
        raise NormalizationError("idea must be in inbox status")
    if row["normalized_json"] is not None:
        raise NormalizationError(
            "normalized_json must be unset before running normalization"
        )

    raw_input = row["raw_input"]
    candidate = normalizer.normalize(raw_input, idea_id)
    if not isinstance(candidate, dict):
        raise NormalizationError("normalizer must return a dict")

    merged = dict(candidate)
    merged["idea_id"] = idea_id

    try:
        validated = assert_valid_idea_record(merged)
    except AssertionError as e:
        raise NormalizationError(f"canonical validation failed: {e}") from e

    cur = conn.execute(
        """
        UPDATE ideas SET normalized_json = ?, status = 'normalized'
        WHERE idea_id = ? AND status = 'inbox' AND normalized_json IS NULL
        """,
        (json.dumps(validated), idea_id),
    )
    conn.commit()
    if cur.rowcount != 1:
        raise NormalizationError("failed to persist normalized idea")

    return validated
