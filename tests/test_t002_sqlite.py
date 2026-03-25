"""T002: SQLite ideas table + validator wired to persisted rows."""

from __future__ import annotations

import json
import sqlite3

import pytest

from tests.support.fixtures import valid_idea
from venture_engine.idea_record_valid import assert_valid_idea_record
from venture_engine.ideas_repo import (
    fetch_idea,
    init_schema,
    insert_idea,
    reverse_normalized_to_inbox,
)


RAW_INPUT_FIXTURE = "Uber for dog grooming"


def test_t002_insert_read_validate_and_forward_and_reverse_gate():
    conn = sqlite3.connect(":memory:")
    init_schema(conn)

    normalized = valid_idea()
    assert normalized["idea_id"]
    insert_idea(
        conn,
        idea_id=normalized["idea_id"],
        raw_input=RAW_INPUT_FIXTURE,
        normalized_obj=normalized,
        row_status="inbox",
    )

    row = fetch_idea(conn, normalized["idea_id"])
    assert row is not None
    assert row["idea_id"] == normalized["idea_id"]
    assert row["raw_input"] == RAW_INPUT_FIXTURE
    assert row["status"] == "inbox"

    parsed = assert_valid_idea_record(row["normalized_json"])
    assert parsed["title"] == "Uber for dog grooming"
    assert json.loads(row["normalized_json"]) == normalized

    cur = conn.execute(
        """
        UPDATE ideas SET status = 'normalized'
        WHERE idea_id = ? AND status = 'inbox'
        """,
        (normalized["idea_id"],),
    )
    conn.commit()
    assert cur.rowcount == 1

    row2 = fetch_idea(conn, normalized["idea_id"])
    assert row2 is not None
    assert row2["status"] == "normalized"

    with pytest.raises(ValueError, match="reverse transition"):
        reverse_normalized_to_inbox(conn, normalized["idea_id"])
