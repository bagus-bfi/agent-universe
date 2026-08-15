# FSD: Submit Application

**Source type:** Functional Specification Document
**Linked PRD:** PRD: Submit Application Experience

## Scope

Authenticated applicants submit a completed application exactly once. The API accepts an idempotency key, validates required identity and product fields, persists the request, and publishes an application-submitted event.

## Child user stories

- US page: Applicant submits a complete application.
- US page: Applicant retries a timed-out submission safely.

## Acceptance criteria

- A signed-in applicant with a valid payload receives `201 Created` and an application identifier.
- The same idempotency key and request body returns the original successful result without a second record or event.
- A missing required field returns a field-level `400` error and creates no record.
- A caller may only submit an application for their own account; an unauthorized request returns `403`.
- An unavailable event publisher returns a retryable server error and preserves no partially submitted application.

## Constraints

- Do not log identity document numbers or full request payloads.
- The API returns a deterministic error code for validation failures.
