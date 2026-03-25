# Decisions (append-only — ADR-lite)

Context → Decision → Consequence

---

**Context** — Scaffold template requires deterministic structure and no omitted files; project is Venture Engine (receipts-first experiment OS) per `VE-CONTEXT.txt`.

**Decision** — Scaffold `docs/` and root contract files first without adding `package.json` or other runtime manifest until stack is chosen (SQLite-first, single-user v0 per spec).

**Consequence** — Repo is documentation- and git-ready immediately; first implementation task remains data layer and stack choice without dependency lock-in.

---

**Context** — The architecture data-flow diagram ends at re-rank backlog but does not specify whether re-ranking is event-driven (e.g. on receipt), scheduled, or manual.

**Decision** — Record the chosen model in this file **before starting T008**. Options to pick from: event-driven, scheduled, manual, or a hybrid; document triggers and failure behavior (e.g. re-rank fails closed vs last-known-good).

**Consequence** — T002–T007 may ship without this decision. T008 must not be implemented until the ADR exists, so receipt and portfolio code paths do not bake in an implicit trigger that later contradicts product intent.

---

**Context** — Overrides were referenced in tasks and persistence lists but the row shape was not spelled out in architecture, inviting implicit drift.

**Decision** — Canonical overrides columns are: `override_id`, `entity_type`, `entity_id`, `original_value`, `new_value`, `reason`, `timestamp`, `actor`, as defined in `docs/01_ARCHITECTURE.md` (Overrides row contract).

**Consequence** — T004 and T008 implementations align to one contract; JSON snapshots for `original_value` / `new_value` stay explicit.

---

**Context** — `normalized_json` must be validated without hand-waving; full JSON Schema is heavier than v0 needs; reuse across app + tests is not yet required.

**Decision** — **Option A (now):** a **small shared test helper** used by automated tests (and callable from app code later if desired) that asserts:

1. Value is **valid JSON** and parses to an **object** (not a bare array/string for the top-level idea record).
2. **Required keys exist** (see table below).
3. **Selected types are sane** (see table); optional **enum** checks for `close_motion` / `delivery_mode` may be added when those enums are fixed — not blocking T002.

**Option B (later):** **JSON Schema** — adopt when the same contract must be enforced in multiple runtimes, API boundaries, or codegen; replace or wrap the helper as needed.

**Idea record validator (Option A) — required keys and types**

JSON keys are **snake_case**. `customer` is an **array of strings** (empty array allowed only if tests explicitly allow — prefer at least one string for realistic data).

| Key | Type (v0) |
|-----|-----------|
| `idea_id` | string, non-empty |
| `title` | string |
| `summary` | string |
| `category` | string |
| `customer` | array of strings |
| `painful_job` | string |
| `workaround` | string |
| `promise` | string |
| `why_now` | string |
| `business_model` | string |
| `close_motion` | string |
| `delivery_mode` | string |
| `guesses` | object containing at least `urgency_guess` and `retention_guess`, each a **number** (use 0–10 scale) |
| `moat` | string |
| `distribution` | array of strings |
| `founder_fit_notes` | string |
| `status` | string |

Canonical field names match the Idea record list in `docs/01_ARCHITECTURE.md` (human-readable “founder fit” → `founder_fit_notes`; “guesses” → object with numeric subfields as above).

**Consequence** — T002 implements the helper first (or alongside the table), then asserts persistence against it. No architecture expansion beyond this ADR and the one-line pointer in `01_ARCHITECTURE.md` unless implementation surfaces a new ambiguity.

---

**Naming alignment (snake_case)**

**Context** — `normalized_json` uses **snake_case** keys; SQLite columns will use their own names (`raw_input`, `normalized_json`, `idea_id`, etc.). Internal Python/TypeScript models could drift to camelCase or different spellings, creating duplicate “translation” layers (DB ↔ JSON ↔ object) that are easy to get wrong.

**Decision** — Stay **intentional**: prefer **one canonical shape** for persisted idea fields — **snake_case** aligned with the validator and JSON — in DB row design, serialized payloads, and in-memory structs **unless** a framework forces a convention at a **single** boundary (e.g. one serializer). Avoid ad-hoc per-field remapping scattered across modules in v0; if a mapping layer is needed later, centralize it and document it here.

**Consequence** — Fewer sneaky mismatches between column names, JSON keys, and code; any exception (e.g. TS front-end camelCase) should be an explicit, bounded adapter — not accidental drift.

---

**Idea record helper implementation (T002)**

**Context** — Validator must stay a thin guard, not a mini schema engine.

**Decision** — `tests/support/idea_record_valid.py` defines `assert_valid_idea_record(value: str | dict) -> dict` that only: (1) parse JSON if `str`; (2) reject invalid JSON; (3) reject non-object top level; (4) assert required keys (`REQUIRED_IDEA_KEYS` set); (5) assert the minimal field types listed in the Idea record ADR (including `guesses.urgency_guess` / `retention_guess` as int/float). On failure raise **`AssertionError`** with a useful message; on success return the parsed `dict`. **Enum checks stay out** for now.

**Consequence** — SQLite persistence lives in `src/venture_engine/ideas_repo.py` (no imports from `tests`). Integration tests load rows and run `assert_valid_idea_record` on `normalized_json` so validation is not detached from DB reality. Move or mirror the helper into shared domain code only when app code needs the same checks.

**Update (T003)** — The helper now lives in **`src/venture_engine/idea_record_valid.py`** (same contract as above). Tests import it from `venture_engine.idea_record_valid` so app and tests share one implementation.

---

**T003 — Normalization lane (boundary + validation gate)**

**Context** — Without a hard gate, “normalization” becomes best-effort: malformed model output gets patched, state advances anyway, portfolio quality degrades.

**Decision** — **Flow**: `raw_input` → **`IdeaNormalizer.normalize(raw_input, idea_id)`** → merge **`idea_id` from row** (row identity outranks normalizer output) → **`assert_valid_idea_record`** → on success `UPDATE` `normalized_json` + `status = 'normalized'`; on failure **`NormalizationError`**, row unchanged (`inbox`, `normalized_json` NULL). **Tests** use **deterministic stubs/fakes only** — no live LLM in T003 verification.

**Consequence** — Implementation: `venture_engine/normalization/service.py` (`run_normalization`), `venture_engine/normalization/normalizer.py` (protocol), `venture_engine/normalization/errors.py`. Inbox capture allows **`normalized_json` NULL** until a validated normalization run succeeds.
