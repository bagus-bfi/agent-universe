# PostgreSQL planning reference

Load this guide only when repository evidence shows PostgreSQL is in scope. Follow the repository’s migration tool, driver, naming conventions, and supported server versions.

## Detection

Identify connection configuration, migration directories/tooling, schema ownership, ORM/query layer, test database strategy, and repository-detected commands. Confirm whether the feature changes tables, constraints, indexes, functions, permissions, or data volume.

## Architecture questions

- Define entities, nullable semantics, ownership, and every relevant `constraint` (including uniqueness, foreign keys, and check rules).
- Plan an additive, reversible `migration`; assess lock duration, table size, backfill batches, compatibility with old binaries, and deploy ordering.
- Choose each `index` from query predicates and cardinality; inspect query plans and avoid speculative indexes or hidden N+1 queries.
- Document transaction boundaries, `lock` behavior, `isolation` level, retry/deadlock handling, and consistency requirements.

## Failure and security checks

Test constraint violations, concurrent writes, deadlocks, statement/transaction timeouts, replica lag, connection pool exhaustion, partial migration, backfill interruption, and `rollback` or forward-fix behavior. Use parameterized queries, least-privilege roles, safe migrations, redacted SQL values, and explicit authorization at the application boundary.

## Test scenarios

Cover migration upgrade and rollback/forward compatibility, empty and large datasets, nullable and boundary values, duplicate/concurrent requests, transaction rollback after each side effect, index-backed and worst-case query plans, and recovery after lock or connection failures.

## Verification evidence

Capture migration SQL/tool output, schema diff, query plans, lock/latency measurements, transaction tests, data-integrity checks, backfill progress, and rollback evidence. State the tested PostgreSQL version and whether evidence came from a production-like dataset.
