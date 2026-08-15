# Requirement Quality

## Hierarchy and authority

Preserve the product hierarchy: **PRD** establishes the outcome, selected **FSD** defines feature behavior and integration detail, and child **US** pages define user-facing story behavior and acceptance criteria. The PRD is authoritative for goals, impacts, metrics, and non-goals. The FSD is authoritative for functional scope, flows, validations, integrations, and data fields. A US is authoritative for story intent and acceptance criteria. The TRD becomes architecture authority only after alignment is accepted.

## Extraction contract

For each source, extract source anchors, actor, trigger, preconditions, behavior, acceptance criteria, validations, data fields, integration points, non-functional requirements, assumptions, and unresolved questions. Label each claim as **Explicit**, **Inferred**, or **Unresolved**. Never present an inference as a confirmed requirement.

Assign a stable ID to each meaningful entity: `FSD-###`, `US-###`, `REQ-###`, `AC-###`, and `Q-###`; use `TRD-###` and `ALIGN-###` when TRD analysis is in scope. A **stable ID** stays with the same semantic entity across revisions; reuse it by source anchor and meaning, not list position. Retire an ID rather than reassign it when its entity is removed.

## Quality checks and escalation

Detect duplicates, unsupported claims, mutually conflicting rules, missing actors, untestable acceptance criteria, and mismatched parent/child scope. Classify gaps as **Blocker** when behavior, security, data handling, or ownership cannot safely be chosen; **Major** when API, storage, integration, rollout, or a material user outcome changes; and **Minor** when it is a low-risk detail that can be tracked without changing the approved approach.

Ask the **Product Owner** questions in a decision-ready format: context and source IDs, observed conflict or omission, impact, options where useful, a recommended answer, owner, and required-by date. Route architecture authority or TRD conflicts to the System Architect. Engineers may make a local decision only when it is reversible, repository-consistent, and does not change product behavior; record it in approved decisions. Any unresolved material question prevents an execution package and `READY_FOR_EXECUTION`.
