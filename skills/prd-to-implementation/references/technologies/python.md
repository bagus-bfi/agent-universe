# Python planning reference

Load this guide only when repository evidence shows Python is part of the selected implementation boundary. Use the project’s actual environment, dependency manager, framework, and commands as the source of truth.

## Detection

Look for `pyproject.toml`, lockfiles, requirements files, package metadata, Python source, and repository-detected commands. Record the supported interpreter versions, dependency groups, test layout, and whether the service is synchronous, asynchronous, or mixed.

## Architecture questions

- Define package/module boundaries and the sync versus `async` boundary. Confirm event-loop ownership, cancellation, timeouts, and whether blocking libraries run outside the loop.
- Specify `typing` strategy, public protocols/interfaces, DTOs, and serialization behavior. Decide where runtime `validation` occurs and how unknown or missing fields are handled.
- State exception contracts: expected domain errors, transport mapping, retryability, logging, and what must never expose credentials or personal data.
- Define dependency injection, configuration loading, resource cleanup, and compatible dependency/version changes. Do not add a framework without repository evidence.

## Failure and security checks

Test malformed payloads, oversized inputs, authorization failures, timeout/cancellation, connection exhaustion, retry storms, partial writes, and cleanup after exceptions. Check secret handling, safe deserialization, dependency vulnerabilities, SSRF/path traversal controls where relevant, and protection against blocking the event loop.

## Test scenarios

Use the project’s `pytest` layout and fixtures for unit, integration, API, and async tests. Include deterministic tests for validation and exception contracts, duplicate/concurrent requests, external dependency failure, transaction rollback, and resource cleanup. Run repository-detected formatter, linter, and type-check commands in addition to `pytest`.

## Verification evidence

Record interpreter and dependency-lock evidence, exact `pytest` and lint/type-check commands, API/schema snapshots, coverage where established, and async or performance evidence when required. Separate observed behavior from inferred behavior and document any dependency upgrade or migration risk.
