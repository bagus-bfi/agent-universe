# Execution Handoff

## Shared package

Execution memory contains durable confirmed context, approved decisions, non-goals, constraints, and unresolved risks. Exclude secrets, raw credentials, private source dumps, transient chain-of-thought, and unapproved assumptions. Break work into atomic `TASK-###` units with clear requirements, dependencies, verification, escalation conditions, and **owned paths**. Build a dependency graph and only group tasks concurrently when their paths and mutable interfaces are independent.

Both launch prompts require this reading order: memory, task index, all referenced task files, technical plan, test plan, and readiness report. They must revalidate source revision and commit SHA, preserve unrelated changes, execute one task boundary at a time, stop on a contradiction, run repository verification, and report changed paths, commands, concrete **completion evidence**, risks, and questions.

## Mode chooser

At handoff, ask the engineer to choose a **mode**: `inline` or `sub-agent` driven. The choice does not change approved requirements, task IDs, or readiness rules.

- **inline** execution uses one Claude Code agent, completes tasks **sequentially**, and does not delegate.
- **sub-agent**-driven execution has a coordinating agent dispatch only dependency-safe tasks, enforce file ownership, review and integrate results, and retain bounded context for each sub-agent: task brief, owned paths, relevant source IDs, interface contracts, verification commands, and report format. If no safe parallel group exists, use a sequential fallback.

Escalate an FSD/TRD/repository contradiction instead of solving it by invention. Do not hand off an execution package unless its readiness status permits it.
