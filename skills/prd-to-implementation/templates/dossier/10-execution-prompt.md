# Claude Code Execution Prompt

Implement the approved dossier for `{{FEATURE_TITLE}}` in the active repository. Do not invent requirements; ask when evidence is insufficient.

Which execution mode do you want: inline or sub-agent-driven?

- [Inline execution](execution/inline-prompt.md)
- [Sub-agent-driven execution](execution/subagent-driven-prompt.md)

## Required reading

Read `09-memory.md`, `tasks-index.md`, every referenced `tasks/TASK-###-<slug>.md`, `08-technical-plan.md`, `06-test-plan.md`, and `11-readiness-report.md` before changing code.

## Execution rules

- Revalidate the commit SHA and source revision.
- Preserve unrelated changes.
- Execute one task boundary at a time.
- Stop on a plan or repository contradiction and report it.
- Run repository verification after implementation.
- Do not execute validation snippets without confirming their safety.

## Completion report

Report changed paths, commands run, concrete evidence, remaining risks, and any follow-up questions.
