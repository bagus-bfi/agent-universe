# Repository Analysis

## Discovery order

Inspect `AGENTS.md`, repository instructions, contribution guidance, and Git status before application code. Capture the current **commit SHA** and note unrelated local changes. Use `rg` first for targeted symbol, route, schema, queue, configuration, and test discovery; widen only when evidence requires it.

Scope investigation to the affected area. Inspect current architecture, API contracts, persistence and migrations, messaging, authorization and secrets handling, observability, deployment/infra, and existing tests. Record paths and commit anchors for every finding. Separate **confirmed evidence** from proposed design so the dossier never turns a guess into current state.

## Boundaries

Identify repository conventions, technology constraints, owners, generated code, compatibility obligations, and verification commands. Analyze related callers and consumers before proposing an interface change. Do not perform **unrelated refactoring** merely because the repository has pre-existing debt; mention it as a non-goal or follow-up. Preserve user changes and do not modify application code while producing planning artifacts.
