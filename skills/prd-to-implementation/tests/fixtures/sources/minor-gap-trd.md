# TRD Architecture: Submit Application (minor gap)

**Expected alignment status:** MINOR_GAPS

## Target architecture

- Use the existing HTTP API module, PostgreSQL transaction, unique idempotency key, and post-commit RabbitMQ event.
- Authorize account ownership and redact sensitive fields from logs.
- Deploy migration before API and use normal rollback ordering.

## Gap

The TRD does not specify the name or threshold for a non-critical validation-failure dashboard metric. The product behavior, interfaces, data handling, security, and repository boundary remain aligned.
