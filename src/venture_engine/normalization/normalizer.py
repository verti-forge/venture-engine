"""Normalizer boundary — swap stub in tests, LLM implementation later."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class IdeaNormalizer(Protocol):
    """Produces a candidate idea dict from raw founder input. Row identity is enforced in the service layer."""

    def normalize(self, raw_input: str, idea_id: str) -> dict[str, Any]:
        ...
