# Technical Planning

## Planning basis

Without a TRD, plan from the repository **current state** and normalized product requirements. Propose the smallest repository-consistent delta. With an `ALIGNED` TRD, translate its target architecture into concrete repository components, interfaces, and rollout work; it does not erase proven repository constraints. With `MINOR_GAPS`, label the plan provisional and identify approvals that prevent readiness. Never use a misaligned or blocked TRD as the basis for execution.

## Required design contract

Document the **current state**, **proposed architecture**, affected components, and consequential alternatives with reasons for rejection. Provide Mermaid flows for material request, event, or state transitions. Explain transaction boundaries, consistency model, retry and idempotency behavior, failure paths, and ownership of side effects.

Specify every new or changed API/event: transport, operation, authorization, request and response schemas, field constraints, defaults, error cases, compatibility, producer/consumer ownership, and a **field dictionary** for each input and output. State source, type, requiredness, validation, persistence, and exposure for every field.

Cover **security** controls: authentication and authorization, tenant/data isolation, PII and secrets, auditability, rate limits, and threat-relevant misuse. Also cover logging/metrics/tracing, alerts, schema migrations, backfills, deployment ordering, feature flags, rollout, monitoring, and **rollback**. For each normally expected section that does not apply, state why it is non-applicable rather than omitting it.
