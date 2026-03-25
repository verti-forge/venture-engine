# Build summaries (append-only)

### 2026-03-25 — Phase: Repo & docs scaffold (T001)

- **What shipped**: Full `docs/` set (00–08) populated from `VE-CONTEXT.txt` (Venture Engine v0); `README.md` with git workflow; `AGENT_CONTRACT.md`; `.gitignore`; empty `src/`, `tests/`, `scripts/`, `.learnings/` with `.gitkeep` where needed.
- **What did not ship**: Application code, database, package manifest (deferred until runtime chosen).
- **Notes**: Template forbids omitting files; append-only sections seeded. Non-goals and milestones aligned with v0 spec in context file.

### 2026-03-25 — Doc pass: T002 + architecture contracts

- **What shipped**: T002 acceptance criteria rewritten with concrete fixture string, INSERT/UPDATE assertions, reverse-transition guard, SQLite in title, verification = automated tests only; `01_ARCHITECTURE` gains backlog re-rank trigger options + ADR-before-T008 rule; overrides row contract (`override_id` through `actor`); `08_DECISIONS` entries for re-rank ADR gate and overrides lock-in; T008 prerequisite line.
- **What did not ship**: Actual re-rank trigger choice (explicitly deferred to ADR pre-T008); T002 code.
- **Notes**: Prevents “representable” drift and hand-query verification; closes overrides schema gap before implementation.

### 2026-03-25 — Idea record validator: Option A

- **What shipped**: ADR in `08_DECISIONS.md` — shared test helper (valid JSON object, required keys, type table including `guesses.urgency_guess` / `retention_guess`); JSON Schema deferred; `01_ARCHITECTURE` Idea record line gets one-line pointer; T002 acceptance adds “validator locked” + helper path hint.
- **What did not ship**: Code for helper or T002 persistence.
- **Notes**: Enum checks for `close_motion` / `delivery_mode` explicitly optional until enums are fixed.

### 2026-03-25 — T002: SQLite + idea record helper

- **What shipped**: `tests/support/idea_record_valid.py` (`assert_valid_idea_record`, `REQUIRED_IDEA_KEYS`); `tests/support/fixtures.py` (`valid_idea`); eight unit tests; `src/venture_engine/ideas_repo.py` (schema, insert, fetch, reverse gate); `tests/test_t002_sqlite.py` (insert/read/validate/forward SQL/reverse `ValueError`); `pyproject.toml` (editable package + pytest `pythonpath`).
- **What did not ship**: Triggers blocking raw SQL reverse UPDATE (v0 gate is application-level only).
- **Notes**: `src` does not import `tests`; validator used on fetched `normalized_json` in integration test.

### 2026-03-25 — T003: Normalization service + stub tests

- **What shipped**: `venture_engine/normalization/` (`IdeaNormalizer` protocol, `NormalizationError`, `run_normalization`); row `idea_id` forced onto candidate before validation; advance only if `assert_valid_idea_record` passes; `ideas.normalized_json` nullable for inbox capture; validator module under `src/`; `tests/test_t003_normalize_sqlite.py` (stubs only, semantic smoke checks).
- **What did not ship**: Live LLM normalizer; founder edit-before-save UI (deferred past T003).
- **Notes**: `CREATE TABLE IF NOT EXISTS` does not migrate existing DB files from NOT NULL `normalized_json` — fresh schema or manual migration for v0.
