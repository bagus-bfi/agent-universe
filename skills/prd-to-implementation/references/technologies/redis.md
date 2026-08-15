# Redis planning reference

Load this guide only when repository evidence shows Redis is used by the feature. Confirm the actual client, deployment topology, persistence mode, eviction policy, and repository conventions before selecting a pattern.

## Detection

Find Redis configuration, client wrappers, key builders, serialization code, TTL policy, test doubles, and repository-detected commands. Classify each use as cache, lock, rate limiter, session/state store, stream, or queue rather than assuming durability.

## Architecture questions

- Define a collision-resistant `key` namespace, versioning, ownership, value schema, size bound, and privacy classification.
- Specify `TTL`, refresh, negative caching, and `invalidation` behavior for every read/write path. Explain stale data tolerance.
- Evaluate `eviction` policy, memory growth, hot keys, persistence, replication, failover, and whether data can be reconstructed.
- Choose `atomic` operations, Lua/transactions, or distributed-lock semantics only when justified; define consistency and retry behavior.

## Failure and security checks

Test cache miss, stale/invalid data, serialization mismatch, unavailable Redis, timeout, failover, eviction, memory pressure, and lock expiry. Protect against cache `stampede` with bounded single-flight/jitter where needed, avoid key injection, redact values, cap payloads, and ensure outage fallback does not bypass authorization or overload the source system.

## Test scenarios

Cover key isolation, TTL expiry and refresh, invalidation races, concurrent writers, duplicate work, atomicity under contention, eviction, restart/failover, schema-version compatibility, and degraded operation without Redis. Include memory and hot-key observations when the feature is high volume.

## Verification evidence

Record key/value examples without secrets, TTL and invalidation tests, atomicity/concurrency evidence, memory/eviction configuration, timeout/fallback behavior, and metrics for hit rate, latency, errors, stampede protection, and memory growth.
