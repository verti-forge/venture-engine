# INSITU (append-only — heartbeat / jump-back-in)

### 2026-03-25 12:00 DONE: Created docs scaffold (00–08), README, AGENT_CONTRACT, .gitignore, placeholder folders per template; content grounded in VE-CONTEXT / Venture Engine v0.

PROOF: docs tree + initial RECEIPT + BUILD SUMMARY + this entry.

NEXT: Run T002 when coding starts; normalize first real idea in dev.

### 2026-03-25 DONE: Tightened T002 acceptance (assertion-level + SQLite + automated tests only); architecture: re-rank loop ADR-before-T008, overrides contract; ADRs appended in 08.

PROOF: RECEIPT below.

NEXT: Implement T002 against tightened criteria; decide re-rank trigger ADR before T008.

### 2026-03-25 DONE: Locked Idea record validation — Option A (shared test helper) in 08_DECISIONS; Option B (JSON Schema) deferred; T002 + architecture one-liner updated.

PROOF: RECEIPT in 06.

NEXT: Implement T002 helper + DB to match ADR table.

### 2026-03-25 DONE: ADR — align DB / JSON / app names (snake_case); avoid scattered translation layers. Pointer in architecture Persistence.

PROOF: `docs/08_DECISIONS.md` Naming alignment.

NEXT: T002 code — keep one canonical shape.

### 2026-03-25 DONE: T002 code — `tests/support/idea_record_valid.py`, pytest unit + SQLite integration, `src/venture_engine/ideas_repo.py`, `pyproject.toml`. 9 tests green.

PROOF: `python -m pytest tests -v` — 9 passed.

NEXT: T003 spec normalizer when ready.

### 2026-03-25 DONE: T003 — `run_normalization` + `IdeaNormalizer` protocol, `NormalizationError`, nullable `normalized_json`, validator in `src/venture_engine/idea_record_valid.py`, stub-only tests (14 pytest).

PROOF: `python -m pytest tests -v` — 14 passed.

NEXT: T004 scoring when ready.
