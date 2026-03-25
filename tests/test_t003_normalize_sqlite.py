"""T003: normalize via boundary → canonical validator → persist; stub/fake only."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

import pytest

from venture_engine.idea_record_valid import assert_valid_idea_record
from venture_engine.ideas_repo import fetch_idea, init_schema, insert_idea
from venture_engine.normalization.errors import NormalizationError
from venture_engine.normalization.normalizer import IdeaNormalizer
from venture_engine.normalization.service import run_normalization

T003_RAW = (
    "A tool that helps contractors track expiring insurance certificates for vendors."
)
T003_IDEA_ID = "idea-t003-001"


def assert_minimal_semantic_alignment(raw: str, obj: dict[str, Any]) -> None:
    """Narrow T003 check — not idea quality scoring."""
    assert len(obj["title"].strip()) > 0
    assert len(obj["summary"].strip()) > 0
    assert len(obj["category"].strip()) > 0
    assert len(obj["painful_job"].strip()) > 0
    assert len(obj["promise"].strip()) > 0
    raw_l = raw.lower()
    blob = json.dumps(obj).lower()
    assert "contractor" in raw_l or "contractor" in blob
    assert any(
        x in blob
        for x in ("certificate", "insurance", "compliance", "track", "expir")
    )


def valid_canonical_candidate(*, divergent_idea_id: str | None = None) -> dict[str, Any]:
    """Deterministic fake normalizer output (aligned to T003_RAW)."""
    return {
        "idea_id": divergent_idea_id or "should-not-matter",
        "title": "COI Tracker for Contractors",
        "summary": "Track expiring insurance certificates for vendor compliance.",
        "category": "vertical_saas",
        "customer": ["contractors"],
        "painful_job": "Tracking expiring insurance certificates for vendors",
        "workaround": "spreadsheets and reminders",
        "promise": "Reduce risk by making vendor insurance tracking visible",
        "why_now": "Document extraction and simple workflow automation are easier now",
        "business_model": "subscription",
        "close_motion": "sales_assisted",
        "delivery_mode": "web_app",
        "guesses": {
            "urgency_guess": 8,
            "retention_guess": 8,
        },
        "moat": "Workflow lock-in around compliance records",
        "distribution": ["direct outreach"],
        "founder_fit_notes": "unknown",
        "status": "normalized",
    }


class StubValidNormalizer:
    """Deterministic stub — not a live model."""

    def __init__(self, *, divergent_idea_id: str | None = None) -> None:
        self.divergent_idea_id = divergent_idea_id

    def normalize(self, raw_input: str, idea_id: str) -> dict[str, Any]:
        assert raw_input == T003_RAW
        return valid_canonical_candidate(divergent_idea_id=self.divergent_idea_id)


class StubInvalidMissingPromiseNormalizer:
    def normalize(self, raw_input: str, idea_id: str) -> dict[str, Any]:
        d = valid_canonical_candidate()
        del d["promise"]
        return d


def _conn() -> sqlite3.Connection:
    c = sqlite3.connect(":memory:")
    init_schema(c)
    insert_idea(
        conn=c,
        idea_id=T003_IDEA_ID,
        raw_input=T003_RAW,
        normalized_obj=None,
        row_status="inbox",
    )
    return c


def test_normalize_persists_valid_record_and_advances_state():
    conn = _conn()
    stub = StubValidNormalizer()
    assert isinstance(stub, IdeaNormalizer)
    out = run_normalization(conn, T003_IDEA_ID, stub)
    assert_valid_idea_record(out)
    row = fetch_idea(conn, T003_IDEA_ID)
    assert row is not None
    assert row["status"] == "normalized"
    assert row["raw_input"] == T003_RAW
    assert row["normalized_json"] is not None
    parsed = assert_valid_idea_record(row["normalized_json"])
    assert parsed["idea_id"] == T003_IDEA_ID
    assert_minimal_semantic_alignment(T003_RAW, parsed)


def test_normalize_invalid_record_does_not_advance_state():
    conn = _conn()
    with pytest.raises(NormalizationError, match="canonical validation failed"):
        run_normalization(conn, T003_IDEA_ID, StubInvalidMissingPromiseNormalizer())
    row = fetch_idea(conn, T003_IDEA_ID)
    assert row is not None
    assert row["status"] == "inbox"
    assert row["normalized_json"] is None


def test_normalize_keeps_raw_input_unchanged():
    conn = _conn()
    before = fetch_idea(conn, T003_IDEA_ID)["raw_input"]
    run_normalization(conn, T003_IDEA_ID, StubValidNormalizer())
    after = fetch_idea(conn, T003_IDEA_ID)["raw_input"]
    assert before == T003_RAW == after


def test_normalized_json_idea_id_matches_row_idea_id():
    conn = _conn()
    run_normalization(
        conn,
        T003_IDEA_ID,
        StubValidNormalizer(divergent_idea_id="wrong-row-id"),
    )
    row = fetch_idea(conn, T003_IDEA_ID)
    assert row is not None
    parsed = assert_valid_idea_record(row["normalized_json"])
    assert parsed["idea_id"] == T003_IDEA_ID


def test_normalize_uses_stub_boundary_not_live_model():
    """Boundary is a class we inject — no LLM in this module path."""
    conn = _conn()
    stub = StubValidNormalizer()
    assert stub.__class__.__name__ == "StubValidNormalizer"
    run_normalization(conn, T003_IDEA_ID, stub)
