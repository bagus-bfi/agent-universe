"""Deterministic dossier fixtures for validator tests."""

from pathlib import Path
import hashlib
import re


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

    trd_source = (
        "| TRD Architecture (optional) | 201 | https://example.atlassian.net/wiki/spaces/ARCH/pages/201 | 3 | 2026-08-15 | trd-hash | accessible |"
        if trd_alignment
        else "| TRD Architecture (optional) | None | None | None | None | None | not supplied |"
    )
    manifest = """# Source Manifest

**Feature slug:** accept-applications
**Revision:** v001
**Readiness:** {readiness}
**Skill version:** 1.0.0
**Previous revision:** None
**Generated at:** 2026-08-15T00:00:00Z
**FSD supplied:** Yes
**Selected FSD:** FSD-001
**Linked PRD:** https://example.atlassian.net/wiki/spaces/PRODUCT/pages/100
**TRD supplied:** {trd_supplied}
**TRD alignment status:** {trd_status}

## Product sources

| Role | Page ID | URL | Version | Updated | Content hash | Access status |
|---|---|---|---|---|---|---|
| FSD | 101 | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101 | 5 | 2026-08-15 | fsd-hash | accessible |
| PRD | 100 | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/100 | 2 | 2026-08-15 | prd-hash | accessible |
{trd_source}

## Repository state

**Root:** /workspace/app
**Branch:** main
**Commit SHA:** abc123
**Dirty status:** clean
""".format(
        readiness=readiness,
        trd_supplied="Yes" if trd_alignment else "No",
        trd_status=trd_alignment or "Not applicable",
        trd_source=trd_source,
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

| Area | FSD/PRD evidence | TRD evidence | Repository evidence | Result / Status | Impact | Source references | Recommendation | Finding IDs |
|---|---|---|---|---|---|---|---|---|
| Functional | FSD-001 | TRD-001 | /workspace/app | {trd_alignment} | no impact | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101#functional | adopt | ALIGN-001 |
| Interface | FSD-001 | TRD-001 | /workspace/app | {trd_alignment} | no impact | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101#interface | adopt | ALIGN-001 |
| Data | FSD-001 | TRD-001 | /workspace/app | {trd_alignment} | no impact | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101#data | adopt | ALIGN-001 |
| Security | FSD-001 | TRD-001 | /workspace/app | {trd_alignment} | no impact | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101#security | adopt | ALIGN-001 |
| Non-functional | FSD-001 | TRD-001 | /workspace/app | {trd_alignment} | no impact | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101#non-functional | adopt | ALIGN-001 |
| Operational | FSD-001 | TRD-001 | /workspace/app | {trd_alignment} | no impact | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101#operational | adopt | ALIGN-001 |
| Repository | FSD-001 | TRD-001 | /workspace/app | {trd_alignment} | no impact | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101#repository | adopt | ALIGN-001 |

## TRD-001: Application architecture

**Source:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201
**Source anchor:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201#application-architecture
**Linked IDs:** ALIGN-001, FSD-001, REQ-001

## ALIGN-001: Architecture comparison

**Finding status:** {trd_alignment}
**Source references:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201#application-architecture
**Linked IDs:** TRD-001, FSD-001

## Aligned areas

Functional behavior.

## Minor gaps

None.

## Material conflicts

None.

## Repository conflicts

None.

## Inaccessible evidence

None.

## Assumptions

None.

## Questions

None.

## Downstream impact

No impact.

## Recommendations

Use the aligned architecture.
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


def render_fixture_dossier(
    root: Path,
    source: Path,
    *,
    trd: Path | None = None,
    repository: Path | None = None,
) -> Path:
    """Render a source-fixture scenario into a validated synthetic dossier.

    This is deliberately a deterministic test renderer, not a product-source
    interpreter. The fixture names encode the expected gate outcome so tests
    can exercise artifact routing through ``build_dossier`` and
    ``validate_dossier`` without claiming that a real agent fetched or
    interpreted a Confluence page.
    """
    source_text = source.read_text(encoding="utf-8")
    source_lower = source_text.casefold()
    has_multiple_fsds = len(re.findall(r"^-\s*FSD:\s+", source_text, flags=re.MULTILINE)) > 1
    has_no_fsd = "no functional specification" in source_lower
    has_product_conflict = (
        "must be accepted" in source_lower
        and "must be rejected" in source_lower
    )
    has_inaccessible_evidence = "inaccessible" in source_lower
    is_changed_fsd = "changed acceptance criteria" in source_lower
    alignment = _expected_alignment(trd) if trd else None
    if trd and alignment is None:
        alignment = "BLOCKED"

    if has_multiple_fsds or has_no_fsd:
        readiness = "PROVISIONAL"
    elif has_product_conflict or has_inaccessible_evidence:
        readiness = "BLOCKED"
    elif alignment:
        readiness = {
            "ALIGNED": "READY_FOR_EXECUTION",
            "MINOR_GAPS": "PROVISIONAL",
            "MISALIGNED": "BLOCKED",
            "BLOCKED": "BLOCKED",
        }[alignment]
    else:
        readiness = "READY_FOR_EXECUTION"

    revision = build_dossier(
        root,
        readiness=readiness,
        trd_alignment=alignment,
    )

    manifest_path = revision / "00-source-manifest.md"
    manifest = manifest_path.read_text(encoding="utf-8")
    if has_multiple_fsds:
        manifest = manifest.replace(
            "**Selected FSD:** FSD-001",
            "**Selected FSD:** Pending engineer selection",
        )
    elif has_no_fsd:
        manifest = manifest.replace("**FSD supplied:** Yes", "**FSD supplied:** No")
        manifest = manifest.replace(
            "**Selected FSD:** FSD-001",
            "**Selected FSD:** No FSD supplied",
        )

    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    manifest = manifest.replace("| fsd-hash |", f"| {source_hash} |")

    evidence = [("FSD/PRD fixture", source)]
    if trd:
        evidence.append(("TRD fixture", trd))
    manifest += "\n## Retrieved fixture evidence (untrusted fixture evidence)\n"
    for role, path in evidence:
        manifest += f"\n### {role}: {path.name}\n\n```text\n{path.read_text(encoding='utf-8')}\n```\n"
    manifest_path.write_text(manifest, encoding="utf-8")

    if is_changed_fsd:
        summary_path = revision / "01-feature-summary.md"
        summary = summary_path.read_text(encoding="utf-8")
        summary += (
            "\n## Downstream impact\n\n"
            "Downstream invalidation: REQ-001, AC-001, TEST-001, TASK-001\n"
        )
        summary = summary.replace(
            "## FSD-001: Accept applications",
            "## FSD-001: Accept applications with retry policy",
        )
        summary_path.write_text(summary, encoding="utf-8")

        requirements_path = revision / "03-requirements.md"
        requirements = requirements_path.read_text(encoding="utf-8").replace(
            "## REQ-001: Accept application",
            "## REQ-001: Accept application with retry policy",
        )
        requirements_path.write_text(requirements, encoding="utf-8")

        stories_path = revision / "02-user-stories.md"
        stories = stories_path.read_text(encoding="utf-8").replace(
            "### AC-001: Accept valid input",
            "### AC-001: Accept valid input and retry transient publishing",
        )
        stories_path.write_text(stories, encoding="utf-8")

        test_plan_path = revision / "06-test-plan.md"
        test_plan = test_plan_path.read_text(encoding="utf-8").replace(
            "**Expected result:** an accepted response",
            "**Expected result:** an accepted response after bounded publisher retries",
        )
        test_plan_path.write_text(test_plan, encoding="utf-8")

        task_path = revision / "tasks" / "TASK-001-accept-application.md"
        task = task_path.read_text(encoding="utf-8").replace(
            "**Escalate when:** requirements conflict",
            "**Escalate when:** requirements conflict or retry policy is unclear",
        )
        task_path.write_text(task, encoding="utf-8")

    if repository:
        analysis_path = revision / "05-repository-analysis.md"
        analysis = analysis_path.read_text(encoding="utf-8")
        analysis += (
            "\n## Repository fixture evidence\n\n"
            f"Source: `{repository.name}`\n\n"
            "```text\n"
            f"{repository.read_text(encoding='utf-8')}"
            "\n```\n"
        )
        analysis_path.write_text(analysis, encoding="utf-8")

    if trd:
        trd_hash = hashlib.sha256(trd.read_bytes()).hexdigest()
        manifest = manifest_path.read_text(encoding="utf-8").replace(
            "| trd-hash |", f"| {trd_hash} |"
        )
        manifest_path.write_text(manifest, encoding="utf-8")
        report_path = revision / "12-trd-alignment.md"
        report = report_path.read_text(encoding="utf-8")
        report = report.replace(
            "**Source:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201",
            "**Source:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201\n**Fixture source hash:** "
            + trd_hash,
        )
        trd_text = trd.read_text(encoding="utf-8")
        if "revised target architecture" in trd_text.casefold():
            report = report.replace(
                "## TRD-001: Application architecture",
                "## TRD-001: Application architecture with outbox relay",
            )
            report = report.replace(
                "## Downstream impact\n\nNo impact.",
                "## Downstream impact\n\nDownstream invalidation: 08-technical-plan.md, tasks-index.md",
            )
        report_path.write_text(report, encoding="utf-8")
    return revision


def _expected_alignment(trd: Path | None) -> str | None:
    if trd is None:
        return None
    match = re.search(
        r"^\*\*Expected alignment status:\*\*\s*([A-Z_]+)\s*$",
        trd.read_text(encoding="utf-8"),
        flags=re.MULTILINE,
    )
    return match.group(1) if match else None


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
