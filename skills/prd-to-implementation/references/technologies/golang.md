# Go planning reference

Load this guide only when repository evidence shows Go is part of the selected implementation boundary. Treat it as a question set, not a prescribed architecture; cite the detected module, package, toolchain, and commands.

## Detection

Confirm `go.mod`, Go source files, generated-code conventions, and repository-detected commands such as `go test`, `go vet`, or a project-specific lint target. Record the commit SHA and the packages that own the feature. Do not infer Go from a README alone.

## Architecture questions

- Which package boundary owns the use case, transport adapter, persistence, and integration clients? Keep dependencies directed inward and avoid unrelated refactoring.
- Where should `context` enter and how will cancellation, deadlines, request IDs, and transaction scope propagate?
- What is the expected `goroutine` lifecycle? Identify ownership, shutdown, bounded work, backpressure, and leak detection for every spawned goroutine.
- Which interfaces are required at the boundary, and where are concrete implementations wired? Prefer small interfaces defined by consumers.
- Define typed `error` contracts: public status mapping, retryability, wrapping, sentinel checks, and safe operator messages.

## Failure and security checks

- Exercise `go test -race` for shared state and ensure race findings are fixed rather than suppressed.
- Check context cancellation on downstream timeouts, client disconnects, shutdown, and partial failures.
- Validate input at transport boundaries, cap body and collection sizes, redact secrets and personal data from errors/logs, and enforce authorization before side effects.
- Review panic recovery only at process boundaries; do not hide programming errors in libraries. Confirm dependency and generated-code provenance.

## Test scenarios

Cover table-driven unit tests, contract tests for handlers/clients, integration tests for real dependencies where repository conventions support them, timeout/cancellation, malformed input, duplicate requests, concurrent calls, partial downstream failure, and graceful shutdown. Run the repository-detected `go test` command and include coverage or benchmark evidence when it is an existing project convention.

## Verification evidence

Capture the exact module/package paths, `go test` (including `-race` when applicable), vet/lint commands, generated-code checks, API contract output, and any load or leak evidence. Record assumptions and unresolved questions instead of claiming unsupported guarantees.
