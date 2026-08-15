# TRD Alignment

## Traceable comparison

Extract each relevant TRD architecture statement as `TRD-001`, `TRD-002`, and so on, with a source anchor. Create `ALIGN-001`, `ALIGN-002`, and so on for findings that link PRD/FSD/US requirement IDs, TRD IDs, and repository evidence. Populate a **comparison matrix** with a result, impact, source references, and recommendation for each area: functional and user-story behavior; APIs and external integrations; data, storage, and messaging; security and privacy; performance, availability, scalability, and observability; deployment, migration, rollout, and rollback; and **repository constraints** including current-state conventions and supported technology.

## Status and decision rules

- `ALIGNED`: no material conflict; the TRD can drive target-architecture translation.
- `MINOR_GAPS`: gaps are bounded, low-risk, and do not alter approved behavior or architecture. Write a provisional plan and record required approvals.
- `MISALIGNED`: a material conflict changes behavior, API, data, security, availability, or rollout. Record the conflict and do not adopt the TRD.
- `BLOCKED`: required TRD or supporting evidence is inaccessible or too ambiguous to assess safely.

A minor gap may be tolerated only when downstream impact is explicit and the responsible authority can approve it. A material conflict needs a decision-ready question to the Product Owner for product behavior and System Architect for architecture authority. Include whether the discrepancy invalidates requirements, QA, API contracts, tasks, or rollout assumptions. When a TRD is `MISALIGNED` or `BLOCKED`, publish the alignment report and questions only: it cannot produce execution artifacts. `MINOR_GAPS` also stays out of execution readiness until approvals are recorded.
