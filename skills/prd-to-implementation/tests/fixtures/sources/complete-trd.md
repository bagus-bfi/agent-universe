# TRD Architecture: Submit Application

**Expected alignment status:** ALIGNED

## Target architecture

- Route authenticated `POST /applications` requests through the existing HTTP API module.
- Validate the request before writing an application row in PostgreSQL.
- Store the idempotency key with the account identifier and request digest under a uniqueness constraint.
- Publish an `application.submitted` RabbitMQ event only after the transaction commits.
- Use Redis only for short-lived rate-limit counters, not application truth.
- Authorize the caller against the account identifier and redact sensitive request fields from logs.
- Emit request, validation-failure, publish-failure, and success metrics; trace the request through persistence and publishing.
- Deploy the schema migration before the API and roll back the API before removing an unused schema column.

## Repository constraints

Use the repository's existing HTTP handler, PostgreSQL migration, RabbitMQ publisher abstraction, and Go test patterns.
