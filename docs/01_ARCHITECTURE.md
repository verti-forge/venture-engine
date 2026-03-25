# Architecture

## Components

| Layer | Responsibility |
|-------|------------------|
| Spec Normalizer | `IdeaNormalizer` boundary → `assert_valid_idea_record` → persist; inbox → `normalized` only if validation passes (`venture_engine.normalization`). Row `idea_id` wins over normalizer output. |
| Scoring Engine | Dimensions → `idea_score` + verdict (kill / park / test / advance). |
| Experiment Selector | Idea shape → `experiment_plan` (type, assets, success/kill criteria, budget/time). |
| Artifact Generator | Minimum materials (copy, scripts, checklists) tied to `experiment_id`. |
| Receipt Logger | Structured outcome: metrics, notes, verdict, evidence links. |
| Pattern Miner | Cross-receipt insights → `learned_pattern` (manual in v0; suggestions later). |
| Portfolio Controller | Idea states, allocation model, stale surfacing, transitions. |
| Control Surface / Review UI | Inbox, detail, scorecard, queue, artifacts, receipts, patterns, board. |

Supporting: optional lightweight queue/job runner; single primary LLM for normalization, scoring, and artifact generation.

## Data flow

```
Raw idea → normalize → score → select experiment → generate artifacts
    → run real-world test → log receipt → extract/update patterns → portfolio state → re-rank backlog
```

Optional future loop: synthetic simulator pass before expensive real tests; simulator + real results feedback (post-v0).

### Backlog re-rank: who closes the loop?

The diagram ends at **re-rank backlog** but does not, by itself, define what **initiates** that step. Candidate models:

| Trigger | Sketch |
|--------|--------|
| **Event-driven** | e.g. receipt persisted or `portfolio_events` row inserted → enqueue or inline recompute of rank/queue views. |
| **Scheduled** | Batch job (cron/worker) periodically refreshes derived sort order or “next to test” lists. |
| **Manual** | Founder runs an explicit action (“refresh queue”) and persistence updates only then. |

**This is intentionally unset in v0 architecture until locked.** It must be decided in `docs/08_DECISIONS.md` **before T008** (receipt-driven portfolio work), because T008 is where “what happens after a receipt” becomes code paths. Do not implement T008 without that ADR; T002–T007 may proceed without it.

### Overrides row (contract)

Log engine/founder overrides for traceability. Canonical columns:

| Column | Role |
|--------|------|
| `override_id` | Primary key (UUID or monotonic id). |
| `entity_type` | What was overridden (e.g. `idea`, `score`, `experiment_plan`, `receipt`). |
| `entity_id` | Foreign identifier to that entity row. |
| `original_value` | Snapshot before change (JSON text recommended for nested fields). |
| `new_value` | Snapshot after change (JSON text recommended). |
| `reason` | Human or system string explaining why. |
| `timestamp` | When the override was recorded (UTC). |
| `actor` | Who applied it (e.g. `founder`, `system`, user id). |

Implementation may store `original_value` / `new_value` as `TEXT` JSON in SQLite; names stay stable for queries and audits.

## Interfaces / contracts

- **Idea record**: `idea_id`, title, summary, category, customer, painful job, workaround, promise, why_now, business_model, close_motion, delivery_mode, guesses, moat, distribution, founder fit, status. **v0 validation** — enforced by a small shared test helper (required keys + types); exact rules in `docs/08_DECISIONS.md` (*Idea record validator*). JSON Schema (reuse across app + tests) is deferred until needed.
- **Score record**: Per-dimension scores, `weighted_total`, `verdict`, `recommended_next_step`, configurable weights, explainable + overridable with reason.
- **Experiment plan**: `experiment_id`, `idea_id`, type, goal, `assets_needed`, `success_criteria`, `kill_criteria`, budget, time limit.
- **Artifact**: Bound to `experiment_id`; type, title, content, version; exportable (e.g. markdown).
- **Receipt**: `receipt_id`, links to experiment and idea, execution metadata, metrics, qualitative notes, verdict, lessons, evidence links. No “complete” without a receipt.
- **Pattern**: Statement, scope, confidence, supporting receipt IDs.
- **Portfolio**: States include inbox → normalized → scored → queued_for_test → testing → validated / parked / killed → build_candidate / active_build as appropriate; events logged in `portfolio_events`.
- **Overrides**: Append-style audit of changes to scored outputs, plans, or other entities — see **Overrides row (contract)** above; not a substitute for receipts.

**Persistence (v0)**: SQLite (T002 onward) or Postgres later; JSON blobs where helpful until schemas stabilize. Tables: `ideas`, `scores`, `experiment_plans`, `artifacts`, `receipts`, `patterns`, `portfolio_events`, `overrides` (see v0 spec and overrides contract in this doc). **Naming**: keep SQL column names and keys inside `normalized_json` aligned on **snake_case** with the same spellings as domain fields; avoid early many-to-many remapping between DB, JSON, and app objects — see `docs/08_DECISIONS.md` (*Naming alignment (snake_case)*).

## Invariants

1. **Receipts over vibes**: No advancement without logged evidence; scores are advisory vs receipts.
2. **Cheapest valid test first**: Product build is downstream of demand proof; explicit build-candidate thresholds.
3. **Structured compression**: Every idea collapses into the same decision shape before comparison.
4. **Explicit kill criteria**: Weak ideas die early; success and kill thresholds on experiments are explicit.
5. **Memory compounds**: Patterns link to receipts; future scoring may reference patterns.
6. **Human authority**: Engine recommends; founder overrides with logged reason.
7. **No silent limbo**: Every idea has visible state and last-action visibility (stale surfacing).

## Failure modes

1. **Over-automation before signal** — Mitigation: founder in loop; reviewable outputs.
2. **Score illusion** — Mitigation: receipts outrank priors; overrides logged.
3. **Artifact addiction** — Mitigation: no progress without a real experiment run.
4. **Backlog bloat** — Mitigation: stale-state surfacing; forced kill/park reviews.
5. **Premature build** — Mitigation: build_candidate rules (e.g. confirmations, WTP, threshold clears).
6. **Simulation over-trust** — Mitigation: simulators filter ideas, not certainty (wind-tunnel, not flight).
7. **Data loss / drift** — Mitigation: append-only discipline on evidence; git + receipts for meaningful changes.
