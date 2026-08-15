# Task 4 alternate-path fix — COMPLETE

## Change

- Added a regression test proving a ready dossier containing both the canonical root `tasks-index.md` and legacy `tasks/index.md` is rejected.
- Updated `validate_dossier` to emit deterministic `UNEXPECTED_TASK_INDEX_PATH` for the legacy nested index while preserving the canonical root path.

## Verification

- Focused validator suite: `python3 -m unittest skills.prd-to-implementation.tests.test_validate_dossier -v` — 19 passed.
- Full package suite: `python3 -m unittest discover -s skills/prd-to-implementation/tests -p 'test_*.py' -v` — 28 passed.
- `git diff --check` — passed.
