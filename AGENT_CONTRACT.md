# Agent contract

All contributors and automated agents **must** follow this contract.

1. **One task at a time** — Work from `docs/02_TASKS.md` in order unless a blocker is recorded in INSITU and PROGRESS.
2. **No silent refactors** — Scope changes belong in RECEIPT, INSITU, and when applicable `docs/08_DECISIONS.md`.
3. **Ask before adding dependencies** — New packages or services require explicit approval; log outcome in `docs/08_DECISIONS.md` if ambiguous.
4. **Every meaningful change requires**:
   - An INSITU entry (`docs/05_INSITU.md`)
   - A RECEIPT entry (`docs/06_RECEIPTS.md`)
5. **After completing a phase or passing acceptance** — Append a BUILD SUMMARY to `docs/07_BUILD_SUMMARIES.md`.
6. **If stopping** — Append PROGRESS (`docs/04_PROGRESS.md`) derived from the INSITU tail (state, open loops, next steps).
7. **If confused** — Ask at most three precise questions; log answers in DECISIONS if they change behavior.
8. **If context bloats** — Propose a clean handoff: active task ID, links to last INSITU / RECEIPT / PROGRESS, and blockers.

Ambiguous requirements: prefer asking once, then log the resolution in `docs/08_DECISIONS.md`.
