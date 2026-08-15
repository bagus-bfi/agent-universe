# Sub-agent-Driven Execution Prompt

Use the shared task graph and delegate only dependency-safe tasks. Enforce explicit file ownership for every delegated task, review each result, and integrate changes deliberately.

## Required reading and rules

Follow the same required reading order and rules in `../10-execution-prompt.md`: revalidate the commit SHA, preserve unrelated changes, execute one task boundary at a time, stop on contradiction, run repository verification, and report evidence.

Use dependency-safe delegation, file ownership, implementer/reviewer separation, and integration checkpoints. Use sequential fallback when concurrency is unsafe or unavailable. Finish with final verification.
