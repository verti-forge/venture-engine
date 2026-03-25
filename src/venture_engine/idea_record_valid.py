"""Canonical idea record validator — minimal checks only (not a schema engine)."""

from __future__ import annotations

import json
from typing import Any

REQUIRED_IDEA_KEYS = frozenset(
    {
        "idea_id",
        "title",
        "summary",
        "category",
        "customer",
        "painful_job",
        "workaround",
        "promise",
        "why_now",
        "business_model",
        "close_motion",
        "delivery_mode",
        "guesses",
        "moat",
        "distribution",
        "founder_fit_notes",
        "status",
    }
)


def assert_valid_idea_record(value: str | dict[str, Any]) -> dict[str, Any]:
    if isinstance(value, str):
        try:
            obj = json.loads(value)
        except json.JSONDecodeError as e:
            raise AssertionError(f"idea record is not valid JSON: {e}") from e
    elif isinstance(value, dict):
        obj = value
    else:
        raise AssertionError(
            f"idea record must be JSON string or dict, got {type(value).__name__}"
        )

    if not isinstance(obj, dict):
        raise AssertionError("idea record must parse to a top-level JSON object")

    missing = REQUIRED_IDEA_KEYS - set(obj.keys())
    if missing:
        raise AssertionError(
            f"idea record missing required keys: {sorted(missing)}"
        )

    _assert_str(obj, "idea_id")
    _assert_str(obj, "title")
    _assert_str(obj, "summary")
    _assert_str(obj, "category")
    _assert_list_of_str(obj, "customer")
    _assert_str(obj, "painful_job")
    _assert_str(obj, "workaround")
    _assert_str(obj, "promise")
    _assert_str(obj, "why_now")
    _assert_str(obj, "business_model")
    _assert_str(obj, "close_motion")
    _assert_str(obj, "delivery_mode")
    _assert_str(obj, "moat")
    _assert_list_of_str(obj, "distribution")
    _assert_str(obj, "founder_fit_notes")
    _assert_str(obj, "status")

    guesses = obj["guesses"]
    if not isinstance(guesses, dict):
        raise AssertionError("idea record field 'guesses' must be an object")

    if "urgency_guess" not in guesses:
        raise AssertionError("idea record guesses missing 'urgency_guess'")
    if "retention_guess" not in guesses:
        raise AssertionError("idea record guesses missing 'retention_guess'")

    if not isinstance(guesses["urgency_guess"], (int, float)):
        raise AssertionError("idea record guesses.urgency_guess must be numeric")
    if not isinstance(guesses["retention_guess"], (int, float)):
        raise AssertionError("idea record guesses.retention_guess must be numeric")

    return obj


def _assert_str(obj: dict[str, Any], key: str) -> None:
    if not isinstance(obj[key], str):
        raise AssertionError(f"idea record field '{key}' must be a string")


def _assert_list_of_str(obj: dict[str, Any], key: str) -> None:
    value = obj[key]
    if not isinstance(value, list):
        raise AssertionError(f"idea record field '{key}' must be a list")
    if not all(isinstance(x, str) for x in value):
        raise AssertionError(f"idea record field '{key}' must be a list of strings")
