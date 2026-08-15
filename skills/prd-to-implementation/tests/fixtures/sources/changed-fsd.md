# FSD: Submit Application

**Source type:** Functional Specification Document
**Linked PRD:** PRD: Submit Application Experience

## Changed acceptance criteria

- A signed-in applicant with a valid payload receives `202 Accepted` and an application identifier while background processing completes.
- The same idempotency key and request body returns the original accepted result without a second record or event.
- Retry a transient publisher failure up to three times with exponential backoff before returning a retryable error.
