# Sub-agent-Driven Execution Prompt

Use the shared task graph and delegate only dependency-safe tasks. Enforce explicit file ownership for every delegated task, review each result, and integrate changes deliberately.

## Required reading and common rules

Read `09-memory.md`, `tasks-index.md`, every referenced `tasks/TASK-###-<slug>.md`, `08-technical-plan.md`, `06-test-plan.md`, and `11-readiness-report.md` before changing code.

- Revalidate the commit SHA and source revision.
- Preserve unrelated changes.
- Execute one task boundary at a time.
- Stop on a plan or repository contradiction and report it.
- Run repository verification after implementation.
- Do not execute validation snippets without confirming their safety.
- Report changed paths, commands run, concrete evidence, remaining risks, and any follow-up questions.

## Sub-agent orchestration

Use dependency-safe delegation, explicit file ownership, implementer/reviewer separation, and integration checkpoints. Use sequential fallback when concurrency is unsafe or unavailable. Finish with final verification.
