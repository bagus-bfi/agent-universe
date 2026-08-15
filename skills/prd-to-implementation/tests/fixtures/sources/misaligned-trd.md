# TRD Architecture: Submit Application (misaligned)

**Expected alignment status:** MISALIGNED

## Proposed architecture

- Accept every duplicate submission and create a new application record.
- Send the application request directly from the HTTP handler to a third-party workflow service.

## Conflict

The FSD requires idempotent duplicate handling, while this TRD creates duplicates. The repository constraint requires use of the existing RabbitMQ publisher boundary rather than a direct third-party call.
