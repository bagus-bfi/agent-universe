# QA Planning

## Risk-based coverage

Derive tests from every requirement, acceptance criterion, API/event field, and technical decision. Cover happy paths plus validation, negative, boundary, **edge**, and **corner** cases; roles and **authorization**; state transitions; idempotency and retries; timeouts and dependency failures; data integrity; duplicate messages; ordering; **concurrency**; migrations and compatibility; observability; performance where relevant; and rollback/feature-flag behavior.

Each `TEST-###` must name linked requirement and acceptance-criterion IDs, preconditions, fixture/data setup, actions, exact expected results, observable assertions, and cleanup. Assertions must verify outputs, persisted state, events, authorization effects, and absence of prohibited side effects as applicable. Avoid assertions that merely restate a manual step.

## Validation snippets

Generate API or feature validation snippets only as reviewable templates. Use environment variables and explicit secret placeholders; never embed tokens, production credentials, or real personal data. Default target selection to a non-**production** environment, require an environment guard before any mutation, choose unique test data, document prerequisites, and include deterministic **cleanup**. Mark destructive or unavailable checks as manual with a reason. The planning skill does not execute generated snippets.
