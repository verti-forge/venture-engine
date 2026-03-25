# Venture Engine

Receipts-first experiment operating system for startup ideas.

Venture Engine turns a chaotic idea backlog into structured hypotheses, explicit scores, the cheapest valid real-world tests, logged outcomes, and cumulative pattern intelligence.

This is **not** a company factory.
It is a:

```text
spec refinery → experiment engine → receipt memory → portfolio controller

---

## Why

Most startup effort gets wasted in one of two ways:

1. building too early from intuition and excitement
2. generating lots of ideas without a system for falsification, evidence, and memory

Venture Engine exists to force a cleaner loop:

```text
raw idea
→ normalize
→ score
→ choose cheapest valid test
→ run experiment
→ log receipt
→ extract pattern
→ re-rank backlog
```

The goal is not more startup theater.
The goal is faster validation, less drift, and better judgment over time.

---

## Current Status

Early internal v0.

What is implemented now:

* SQLite-backed `ideas` table
* canonical idea-record validator
* tested persistence for raw idea rows
* tested normalization flow:

  * fetch inbox row
  * call normalizer boundary
  * validate canonical record
  * persist `normalized_json`
  * advance `inbox -> normalized`
* failure path that rejects invalid normalization without advancing state

What is intentionally **not** implemented yet:

* live LLM/provider integration in tests
* scoring engine
* experiment selection
* artifact generation
* receipts UI / pattern mining UI
* autonomous execution
* market simulation

---

## Core Principles

### Receipts over vibes

No advancement without logged evidence.

### Cheapest valid test first

Product build is downstream of proof.

### Structured compression

Every idea must collapse into the same decision shape before comparison.

### Human final authority

The engine recommends; the founder can override with reason.

### Memory compounds

Patterns should accumulate from receipts, not disappear with each session.

---

## Architecture (v0 spine)

| Layer                | Responsibility                                    |
| -------------------- | ------------------------------------------------- |
| Spec Normalizer      | Raw text → canonical idea record                  |
| Scoring Engine       | Explicit dimensions → verdict                     |
| Experiment Selector  | Pick cheapest valid next test                     |
| Artifact Generator   | Create only the materials needed to run that test |
| Receipt Logger       | Store metrics, notes, verdict, evidence           |
| Pattern Miner        | Extract reusable lessons across experiments       |
| Portfolio Controller | Track state, stale items, and allocation          |
| Control Surface      | Founder review and decision UI                    |

Current implementation is focused on the first durable spine:

```text
idea persistence
+ canonical validation
+ normalization boundary
+ state transition discipline
```

---

## Repository Shape

```text
src/
  venture_engine/
    idea_record_valid.py
    ideas_repo.py
    normalization/
      errors.py
      normalizer.py
      service.py

tests/
  support/
    fixtures.py
  test_idea_record_valid.py
  test_t002_sqlite.py
  test_t003_normalize_sqlite.py

docs/
  01_ARCHITECTURE.md
  02_TASKS.md
  04_PROGRESS.md
  05_INSITU.md
  06_RECEIPTS.md
  07_BUILD_SUMMARIES.md
  08_DECISIONS.md
```

---

## Canonical Idea Record

The canonical idea record is the executable contract for normalized ideas.

Current required keys:

* `idea_id`
* `title`
* `summary`
* `category`
* `customer`
* `painful_job`
* `workaround`
* `promise`
* `why_now`
* `business_model`
* `close_motion`
* `delivery_mode`
* `guesses`
* `moat`
* `distribution`
* `founder_fit_notes`
* `status`

`guesses` currently requires:

* `urgency_guess`
* `retention_guess`

Validation is intentionally lightweight in v0:

* top-level must be a JSON object
* required keys must exist
* core field types must match
* no schema engine yet
* enums can harden later

Canonical naming is `snake_case` and should stay aligned across persisted fields and `normalized_json`.

---

## T002 / T003 Ground Truth

### T002

Persistence contract for ideas is real and tested.

* insert idea row
* read row back
* validate `normalized_json` shape when present
* enforce forward state transition semantics
* guard reverse transition at the application/repository path

### T003

Normalization lane is real and tested.

* load inbox row
* require `normalized_json IS NULL`
* call a normalizer boundary
* force row `idea_id` over candidate identity
* validate candidate via canonical helper
* persist only on pass
* advance `inbox -> normalized` only on pass
* invalid normalization raises `NormalizationError` and leaves row unchanged

Tests use deterministic stubs, not live model calls.
That is intentional: T003 proves the lane, not provider intelligence.

---

## Running Tests

From the project root:

```bash
pytest tests -v
```

Current expected result:

```text
14 passed
```

---

## Development Posture

This repo is being built with a strict separation between:

* **contract truth**
* **adapter truth**
* **model/output quality**

That means:

* persistence and state machine behavior are tested deterministically
* live LLM behavior is deferred to later integration/eval work
* docs are append-only and track decisions, receipts, and build summaries

The goal is to avoid fake progress and architecture drift.

---

## Near-Term Roadmap

Next major layers after current implementation:

1. scoring engine
2. experiment selector
3. artifact generation for first experiment types
4. receipt logging and verdicting
5. portfolio summary / ranking surface

The intended progression is:

```text
backlog
→ normalized ideas
→ scored queue
→ experiment plans
→ receipts
→ patterns
```

---

## Non-Goals (v0)

* autonomous startup factory
* broad growth automation platform
* polished third-party SaaS
* market simulator
* multi-agent swarm system
* generalized codegen IDE

v0 is an **internal founder operating system** for idea triage and validation.

---

## Design Ethos

Venture Engine is built for:

* founders with too many specs
* people who overbuild before proof
* operators who want cumulative learning, not disconnected experiments

It should feel less like a startup toy and more like a compact judgment system:

```text
small boundary rules
clear state
explicit evidence
compounding memory
```

---

## License

TBD
