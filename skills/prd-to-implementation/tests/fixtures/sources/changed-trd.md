# TRD Architecture: Submit Application (revised)

**Expected alignment status:** ALIGNED

## Revised target architecture

- Replace the existing synchronous publish adapter with an outbox relay component.
- Retry transient relay delivery failures five times using capped exponential backoff.
- Preserve the PostgreSQL idempotency constraint and account-ownership authorization.
