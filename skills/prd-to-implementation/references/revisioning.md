# Revisioning

## Immutable history

Publish each dossier revision as an **immutable** `vNNN` directory. A managed feature `index.md` points to the latest revision and lists history; do not overwrite historical artifacts. Keep user-provided source references and manual approval inputs separate from generated revision content.

Use stable-ID matching to reuse FSD, US, requirement, and test identities across versions. Reuse `TRD-###` and `ALIGN-###` IDs when their semantic statement or finding persists. Mark removed entities as **retired** rather than recycling IDs. Run the comparator against the prior revision and report entities as **added**, **modified**, unchanged, or **removed**.

## Semantic impact

Codex classifies changes semantically, not just by text diff: source fingerprints, requirements, APIs, tests, decisions, tasks, and readiness can invalidate one another. A linked-PRD/FSD change or **TRD fingerprint** change triggers focused reassessment of its downstream architecture, alignment findings, QA coverage, and execution artifacts. State all downstream invalidation explicitly.

Readiness status is one of `BLOCKED`, `PROVISIONAL`, or `READY_FOR_EXECUTION`. Use `BLOCKED` for incomplete analysis or inaccessible/contradictory evidence, `PROVISIONAL` for known approvals or material questions, and `READY_FOR_EXECUTION` only after all gates pass. Record TRD status independently as `ALIGNED`, `MINOR_GAPS`, `MISALIGNED`, or `BLOCKED`; a non-aligned status cannot be silently upgraded by revisioning.
