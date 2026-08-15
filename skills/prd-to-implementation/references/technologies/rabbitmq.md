# RabbitMQ planning reference

Load this guide only when repository evidence shows RabbitMQ is in scope. Use the detected client, broker version, topology-as-code, and operational conventions.

## Detection

Identify producer/consumer modules, connection settings, topology declarations, serialization/schema definitions, test harnesses, and repository-detected commands. Record the exchange, queue, binding, routing key, ownership, and delivery mode.

## Architecture questions

- Define `exchange`, `queue`, binding, routing, durability, and ownership for each message. Explain topology deployment and compatibility.
- Specify publisher confirms, consumer `acknowledgement`, visibility/redelivery behavior, prefetch, concurrency, and graceful shutdown.
- Define `retry` limits/backoff, `dead-letter` exchange/queue, poison-message handling, and operator replay procedures.
- Make handlers safe under redelivery with explicit `idempotency`; document required `ordering`, partitioning, correlation IDs, and schema evolution.

## Failure and security checks

Test broker outage, reconnect, publish-confirm failure, consumer crash before/after acknowledgement, duplicate delivery, malformed or oversized messages, poison messages, retry storms, queue buildup, and ordering violations. Use least-privilege credentials, TLS where supported, bounded payloads, safe deserialization, and redacted logs.

## Test scenarios

Cover routing correctness, durable recovery, acknowledgement timing, retry/dead-letter behavior, idempotent duplicate processing, concurrent consumers, prefetch/backpressure, schema compatibility, graceful shutdown, and replay. Include load tests for throughput, latency, queue depth, and consumer recovery when the repository supports them.

## Verification evidence

Capture topology declarations, publisher/consumer contract tests, confirm/ack traces, retry and dead-letter counts, idempotency evidence, schema version tests, queue-depth/lag metrics, and outage/recovery observations. Record broker/client versions and any assumptions about delivery guarantees.
