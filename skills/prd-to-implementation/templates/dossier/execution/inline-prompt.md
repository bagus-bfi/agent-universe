# Inline Execution Prompt

Use the shared task graph and execute tasks sequentially in the current Claude Code session.

## Required reading and common rules

Read `09-memory.md`, `tasks-index.md`, every referenced `tasks/TASK-###-<slug>.md`, `08-technical-plan.md`, `06-test-plan.md`, and `11-readiness-report.md` before changing code.

- Revalidate the commit SHA and source revision.
- Preserve unrelated changes.
- Execute one task boundary at a time.
- Stop on a plan or repository contradiction and report it.
- Run repository verification after implementation.
- Do not execute validation snippets without confirming their safety.
- Report changed paths, commands run, concrete evidence, remaining risks, and any follow-up questions.

## Inline orchestration

- The inline rule is: do not delegate tasks to other agents. Keep implementation, review, and verification in this session.
