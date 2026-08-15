"""Deterministic dossier fixtures for validator tests."""

from pathlib import Path


def build_dossier(
    root: Path,
    readiness: str = "READY_FOR_EXECUTION",
    cycle: bool = False,
    open_major: bool = False,
    trd_alignment: str | None = None,
) -> Path:
    """Build a minimal, mechanically valid synthetic dossier revision."""
    revision = root / "revision"
    tasks = revision / "tasks"
    execution = revision / "execution"
    tasks.mkdir(parents=True)

    manifest = """# Source Manifest

**Readiness:** {readiness}
**FSD supplied:** Yes
**Selected FSD:** FSD-001
**Linked PRD:** https://example.atlassian.net/wiki/spaces/PRODUCT/pages/100
**TRD supplied:** {trd_supplied}
{trd_status}
""".format(
        readiness=readiness,
        trd_supplied="Yes" if trd_alignment else "No",
        trd_status=(f"**TRD alignment status:** {trd_alignment}" if trd_alignment else ""),
    )
    _write(revision / "00-source-manifest.md", manifest)
    _write(
        revision / "01-feature-summary.md",
        """# Feature Summary

## FSD-001: Accept applications

**Source:** https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101
**Linked PRD:** https://example.atlassian.net/wiki/spaces/PRODUCT/pages/100
""",
    )
    _write(
        revision / "02-user-stories.md",
        """# User Stories

## US-001: Submit an application

**Source:** https://example.atlassian.net/wiki/spaces/PRODUCT/pages/102
**Requirements:** REQ-001, REQ-002

### AC-001: Accept valid input

**Requirements:** REQ-001

## US-002: See a duplicate response

**Source:** https://example.atlassian.net/wiki/spaces/PRODUCT/pages/103
**Requirements:** REQ-002

### AC-002: Reject duplicate input

**Requirements:** REQ-002
""",
    )
    _write(
        revision / "03-requirements.md",
        """# Requirements

## REQ-001: Accept application

**Source:** https://example.atlassian.net/wiki/spaces/PRODUCT/pages/104
**User stories:** US-001
**Acceptance criteria:** AC-001

## REQ-002: Reject duplicate

**Source:** inputs/approved-decisions.md#duplicate-policy
**User stories:** US-001, US-002
**Acceptance criteria:** AC-002
""",
    )
    questions = """# Product Questions
"""
    if open_major:
        questions += """
## Q-001: Confirm duplicate retention

**Severity:** Major
**Status:** Open
**Affected IDs:** REQ-002
"""
    _write(revision / "04-product-questions.md", questions)
    _write(revision / "05-repository-analysis.md", "# Repository Analysis\n\nRepository evidence.\n")
    _write(
        revision / "06-test-plan.md",
        """# Test Plan

## TEST-001: Valid application is accepted

**Requirements:** REQ-001
**Acceptance criteria:** AC-001
**Input:** a valid application
**Expected result:** an accepted response
**Assertions:** status is accepted
**Cleanup:** none

## TEST-002: Duplicate application is rejected

**Requirements:** REQ-002
**Acceptance criteria:** AC-002
**Input:** the same idempotency key twice
**Expected result:** a duplicate response
**Assertions:** status is duplicate
**Cleanup:** none
""",
    )
    _write(revision / "07-validation-scripts.md", "# Validation Scripts\n\nNo scripts.\n")
    implementation_map = (
        "TASK-001 implements REQ-001. TASK-002 implements REQ-002."
        if readiness == "READY_FOR_EXECUTION"
        else "Execution tasks are withheld until the dossier is ready."
    )
    _write(
        revision / "08-technical-plan.md",
        """# Technical Plan

## Current state

Existing endpoint.

## Proposed architecture

Application service validates requests.

## API and event contracts

POST /applications accepts an application.

## Field dictionary

application_id is a required string.

## Security

Authenticated callers only.

## Observability

Record request metrics.

## Data, migration, rollout, and rollback

No migration; deploy gradually and rollback the release.

## Implementation map

{implementation_map}

### DEC-001: Keep idempotency key

**Decision:** retain keys
""".format(implementation_map=implementation_map),
    )
    _write(revision / "11-readiness-report.md", f"# Readiness Report\n\n**Readiness:** {readiness}\n")

    if trd_alignment:
        _write(
            revision / "12-trd-alignment.md",
            f"""# TRD Alignment

**Alignment status:** {trd_alignment}

## Comparison matrix

| Area | Result |
|---|---|
| Functional | {trd_alignment} |

## TRD-001: Application architecture

**Source:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201
**Linked IDs:** FSD-001, REQ-001

## ALIGN-001: Architecture comparison

**Finding status:** {trd_alignment}
**Linked IDs:** TRD-001, FSD-001

## Aligned areas

Functional behavior.

## Minor gaps

None.

## Material conflicts

None.

## Repository conflicts

None.

## Questions

None.

## Downstream impact

No impact.
""",
        )

    if readiness == "READY_FOR_EXECUTION":
        _write(revision / "09-memory.md", "# Execution Memory\n\nREQ-001 and REQ-002.\n")
        _write(
            revision / "10-execution-prompt.md",
            """# Execution Prompt

Read 09-memory.md, tasks-index.md, 08-technical-plan.md, 06-test-plan.md, and 11-readiness-report.md.
Choose inline or sub-agent-driven execution. Run verification.
""",
        )
        execution.mkdir()
        shared_prompt = (
            "Read 09-memory.md, tasks-index.md, 08-technical-plan.md, "
            "06-test-plan.md, and 11-readiness-report.md. Run verification."
        )
        _write(execution / "inline-prompt.md", f"# Inline Execution Prompt\n\n{shared_prompt}\n")
        _write(execution / "subagent-driven-prompt.md", f"# Sub-agent-Driven Execution Prompt\n\n{shared_prompt}\n")
        _write(
            revision / "tasks-index.md",
            """# Task Index

TASK-001 then TASK-002.
""",
        )
        task_1_dependencies = "TASK-002" if cycle else "None"
        _write(
            tasks / "TASK-001-accept-application.md",
            f"""# TASK-001: Accept application

**Requirements:** REQ-001
**Dependencies:** {task_1_dependencies}
**Owned paths:** service/application.py
**Verification:** TEST-001
**Acceptance criteria:** AC-001
**Escalate when:** requirements conflict
""",
        )
        _write(
            tasks / "TASK-002-reject-duplicate.md",
            """# TASK-002: Reject duplicate

**Requirements:** REQ-002
**Dependencies:** TASK-001
**Owned paths:** service/idempotency.py
**Verification:** TEST-002
**Acceptance criteria:** AC-002
**Escalate when:** requirements conflict
""",
        )
    return revision


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
