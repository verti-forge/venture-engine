# Risks

| Area | Risk | Mitigation hint |
|------|------|-----------------|
| Product | Over-automation before enough real signal | Keep founder in loop; require reviewable outputs before scaling automation. |
| Product | Score illusion displacing evidence | Treat scores as advisory; receipts and overrides outrank priors in decisions. |
| Product | Artifact generation without experiments | Gate “done” on receipt + verdict; no advancement without logged test. |
| Product | Backlog bloat and stale ideas | Stale surfacing; periodic forced kill/park review in portfolio controller. |
| Product | Premature build escalation | Enforce explicit build-candidate thresholds (confirmations, WTP, LP thresholds). |
| Technical | JSON/schema drift while iterating | Version normalized blobs; migrate carefully; tests on fixture ideas. |
| Technical | LLM cost or inconsistency in normalize/score/artifacts | Cache prompts; golden tests; human edit before save on critical paths. |
| Security | Single-user v0 expanding without auth | Plan auth boundary before multi-tenant or external data; secrets out of repo. |
| Unknowns | Real CAC/LTV and channel behavior | Start with cheap tests; expand analytics ingestion in v1+ as needed. |
| Unknowns | Market simulator accuracy if added later | Use as filter only; combine with real experiments; feedback loop into priors. |
