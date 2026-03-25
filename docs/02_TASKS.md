# Tasks

Ordered, acceptance-first. IDs are stable; complete in order unless a dependency blocks.

---

## T001 — Repository & docs scaffold

- **Description**: Establish `docs/` append-only structure, agent contract, README git workflow, and placeholder folders (`src/`, `tests/`, `scripts/`, `.learnings/`) per project scaffold rules.
- **Files likely touched**: `docs/*.md`, `README.md`, `AGENT_CONTRACT.md`, `.gitignore`, directory placeholders.
- **Acceptance**
  - [ ] All required doc files exist and are append-only compatible.
  - [ ] `AGENT_CONTRACT.md` matches mandatory workflow (INSITU, RECEIPT, BUILD SUMMARY, PROGRESS).
  - [ ] README documents commit format and workflow.
  - [ ] Initial entries exist in `04_PROGRESS`, `05_INSITU`, `06_RECEIPTS`, `07_BUILD_SUMMARIES`.
- **Verification method**: List tree; open each new doc; confirm formats.
- **Safety / rollback**: Docs-only; revert single files or `git checkout` if versioned.

---

## T002 — Data layer: ideas + provenance (SQLite)

- **Description**: Add persistence for `ideas` (raw input, normalized JSON, state, timestamps) and normalization provenance as per v0 data model. **`normalized_json` must pass the Idea record validator** defined in `docs/08_DECISIONS.md` (*Idea record validator, Option A*): shared test helper — valid JSON, required keys, sane types; JSON Schema (Option B) explicitly later.
- **Files likely touched**: `src/**`, migration or schema files, `tests/**` (include shared helper used by tests, e.g. `tests/support/idea_record_valid.py` or equivalent — path by stack).
- **Acceptance**
  - [x] **Validator locked**: A single shared helper (imported by T002 tests) implements Option A from `08_DECISIONS.md` and is the only definition of “valid idea record” for T002 (`tests/support/idea_record_valid.py`).
  - [x] **Insert**: Given `raw_input` exactly `"Uber for dog grooming"`, an INSERT returns a persisted row with non-null `idea_id`, `raw_input` equal to that string, and `normalized_json` that parses as JSON and passes that helper (not eyeballing).
  - [x] **Read**: The same row loads by `idea_id` with identical `raw_input` and semantically equivalent `normalized_json`.
  - [x] **Forward transition**: `UPDATE ideas SET status = 'normalized' WHERE idea_id = ? AND status = 'inbox'` affects exactly one row when the row is inbox; subsequent read shows `status = 'normalized'`.
  - [x] **Reverse guard**: Transition `normalized` → `inbox` is either impossible (constraint, trigger, or application rule rejects the UPDATE) or only allowed through an explicit, documented gate (e.g. admin-only path with audit) — same behavior asserted in tests (v0: `venture_engine.ideas_repo.reverse_normalized_to_inbox` raises `ValueError`).
- **Verification method**: **Automated tests** (unit or integration) against SQLite — not manual queries. Tests must assert the bullets above; CI or default `pytest`/`cargo test`/etc. run must execute them. Hand-run SQL is optional debugging only and does not satisfy T002.
- **Safety / rollback**: Migrations reversible or fresh DB for dev.

---

## T003 — Normalize raw idea via normalizer boundary, validate against canonical idea-record helper, persist, and advance inbox → normalized

- **Description**: Raw input → **normalizer boundary** → **canonical validator** (`assert_valid_idea_record`) → persist `normalized_json` → advance `status` to `normalized` **only** when validation passes. Not “call model and save whatever.” Row identity (`idea_id`) is canonical: service overwrites any divergent `idea_id` on the candidate before validation/persist.
- **Files likely touched**: `src/venture_engine/normalization/**`, `src/venture_engine/idea_record_valid.py` (shared validator), `src/venture_engine/ideas_repo.py`, `tests/test_t003_normalize_sqlite.py`, stub normalizers in tests only.
- **Preconditions (tests)**: An `ideas` row exists with fixed `raw_input`, `status = 'inbox'`, `normalized_json` **NULL**.
- **Acceptance**
  - [x] **Success path**: Given `raw_input` exactly `"A tool that helps contractors track expiring insurance certificates for vendors."`, invoking `run_normalization` with a **deterministic stub** normalizer returns a candidate that passes the shared validator; persisted `normalized_json` is non-null, passes the validator, `raw_input` unchanged, `status = 'normalized'`.
  - [x] **Semantic alignment (minimal)**: After success, `title` / `summary` / `category` / `painful_job` / `promise` non-empty; raw or normalized blob reflects contractors / certificates / tracking at a basic level (narrow test checks — not idea quality scoring).
  - [x] **Identity**: Persisted `normalized_json.idea_id` matches the row `idea_id`; normalizer may return a divergent `idea_id` — service forces row identity before validation.
  - [x] **Failure path**: If the normalizer returns a dict that fails canonical validation (e.g. missing `promise`), the row stays `inbox`, `normalized_json` stays unset, and failure is surfaced via **`NormalizationError`** (no silent patch, no state advance).
- **Verification method**: **Automated tests only** — stub/fake normalizer (`pytest tests/test_t003_normalize_sqlite.py` + validator tests); live LLM calls do **not** satisfy T003.
- **Safety / rollback**: `normalized_json` nullable for inbox capture; fresh DBs use updated `init_schema` (existing SQLite files may need manual migration in v0).

---

## T004 — Scoring engine + scorecard

- **Description**: Score normalized ideas with configurable weights; output verdict and explanation; support override with logged reason.
- **Files likely touched**: `src/**`, `scores` table or equivalent, `tests/**`, UI if bundled.
- **Acceptance**
  - [ ] Every normalized idea can be scored.
  - [ ] Weights configurable; explanation visible; override path writes to `overrides`.
- **Verification method**: Golden scores for 2–3 fixture ideas; override audit test.
- **Safety / rollback**: Re-score from stored inputs; preserve override rows.

---

## T005 — Portfolio list + filters (Milestone 1 exit)

- **Description**: Surface ideas by state, score, category; answer “top N to test next” with rationale hook (score + next-step field).
- **Files likely touched**: `src/**`, UI components, `tests/**`.
- **Acceptance**
  - [ ] Ingest and score 25 backlog ideas (or seed fixtures) end-to-end in dev.
  - [ ] Portfolio list shows ranked queue with filters.
- **Verification method**: Seed script + manual or E2E checklist.
- **Safety / rollback**: Read-only export of DB before bulk operations.

---

## T006 — Experiment selector + plan record

- **Description**: Map scored idea → `experiment_plan` with type, assets, success/kill criteria, budget/time limits.
- **Files likely touched**: `src/**`, `experiment_plans` storage, `tests/**`.
- **Acceptance**
  - [ ] Each scored idea gets a recommended next experiment.
  - [ ] Thresholds explicit; alternate experiment selectable with override receipt path (documented).
- **Verification method**: Matrix of idea shapes → expected experiment types; DB assertions.
- **Safety / rollback**: Version experiment plans; keep history if schema allows.

---

## T007 — Artifact generator (v0 artifact set)

- **Description**: Generate one-pager, LP/waitlist/pricing copy, outreach variants, interview script, intake questions, ad copy, checklist; tie to `experiment_id`; regenerate/compare versions; export markdown.
- **Files likely touched**: `src/**`, `artifacts` storage, `tests/**`.
- **Acceptance**
  - [ ] Artifacts for at least three experiment types in acceptance tests.
  - [ ] Multiple versions; export/copy path works.
- **Verification method**: Generate fixtures; diff versions; export smoke test.
- **Safety / rollback**: Artifacts versioned; soft-delete or archive old versions.

---

## T008 — Receipt logger + portfolio transitions

- **Prerequisite**: ADR in `docs/08_DECISIONS.md` for **backlog re-rank trigger** (see `docs/01_ARCHITECTURE.md` — *Backlog re-rank: who closes the loop?*). Do not start T008 until that decision exists.
- **Description**: Require receipt to close an experiment; verdict drives state; qualitative + quantitative; evidence links.
- **Files likely touched**: `src/**`, `receipts`, `portfolio_events`, UI, `tests/**`.
- **Acceptance**
  - [ ] Cannot mark experiment complete without receipt.
  - [ ] Verdicts: kill, park, advance, repeat, pivot as applicable; state machine matches spec.
- **Verification method**: Attempt complete without receipt (must fail); full happy path with events.
- **Safety / rollback**: Receipt immutability or append-only amendments per policy.

---

## T009 — Pattern library (manual v0)

- **Description**: Create patterns, link supporting receipts; surface in UI or reports.
- **Files likely touched**: `src/**`, `patterns`, `tests/**`.
- **Acceptance**
  - [ ] At least five patterns can be stored with receipt links (dev seed OK).
- **Verification method**: CRUD + link integrity tests.
- **Safety / rollback**: Detach links before delete; backup patterns table.

---

## T010 — Control surface polish + metrics hooks

- **Description**: Tighten review UX (next action, state clarity); optional counters for system/quality/portfolio metrics from v0 spec.
- **Files likely touched**: `src/**`, `docs/04_PROGRESS` or metrics doc if separate.
- **Acceptance**
  - [ ] Key screens navigable: inbox, detail, scorecard, queue, artifacts, receipts, patterns, board.
  - [ ] Stale ideas surfaced per rules.
- **Verification method**: UX checklist; optional metric query smoke tests.
- **Safety / rollback**: UI-only rollbacks via version control.
