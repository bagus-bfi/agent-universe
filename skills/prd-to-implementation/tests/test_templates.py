from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates" / "dossier"

REQUIRED = {
    "index.md": ("# {{FEATURE_TITLE}}", "**Latest revision:**", "## Revision history"),
    "approved-decisions.md": ("# Approved Local Decisions", "## Decision format"),
    "00-source-manifest.md": ("# Source Manifest", "**Readiness:**", "## Product sources", "## Repository state"),
    "01-feature-summary.md": ("# Feature Summary", "## Goal", "## Impact", "## Success metrics", "## Non-goals"),
    "02-user-stories.md": ("# User Stories", "## US-001:", "**Source:**", "### Acceptance criteria", "#### AC-001:"),
    "03-requirements.md": ("# Requirements", "## REQ-001:", "**User stories:**", "**Acceptance criteria:**"),
    "04-product-questions.md": ("# Product Questions", "## Q-001:", "**Severity:**", "**Status:**"),
    "05-repository-analysis.md": ("# Repository Analysis", "## Repository instructions", "## Current-state evidence", "## Constraints"),
    "06-test-plan.md": ("# Test Plan", "## TEST-001:", "**Requirements:**", "**Assertions:**"),
    "07-validation-scripts.md": ("# Validation Scripts", "## Safety", "**Production-safe:**", "**Cleanup:**"),
    "08-technical-plan.md": ("# Technical Plan", "## Current state", "## Proposed architecture", "## API and event contracts", "## Field dictionary", "## Security", "### DEC-001:"),
    "09-memory.md": ("# Execution Memory", "## Confirmed context", "## Approved decisions", "## Non-goals"),
    "10-execution-prompt.md": ("# Claude Code Execution Prompt", "Which execution mode do you want", "inline", "sub-agent-driven", "## Required reading", "## Execution rules", "## Completion report"),
    "inline-prompt.md": ("# Inline Execution Prompt", "shared task graph", "sequential", "verification"),
    "subagent-driven-prompt.md": ("# Sub-agent-Driven Execution Prompt", "dependency-safe", "file ownership", "sequential fallback", "final verification"),
    "11-readiness-report.md": ("# Readiness Report", "**Readiness:**", "**Validator result:**", "## Coverage"),
    "12-trd-alignment.md": ("# TRD Alignment", "**Alignment status:**", "## Comparison matrix", "## Material conflicts", "## Recommendations"),
    "task.md": ("# TASK-001:", "**Requirements:**", "**Dependencies:**", "**Verification:**", "**Escalate when:**"),
    "tasks-index.md": ("# Task Index", "## Dependency graph", "## Execution order", "## Concurrency-safe groups"),
    "subagent-prompt.md": ("# Sub-agent Prompt", "**Task:**", "**Owned paths:**", "## Output contract"),
}


class TemplateTests(unittest.TestCase):
    def test_required_templates_and_markers_exist(self):
        for name, markers in REQUIRED.items():
            text = (TEMPLATES / name).read_text(encoding="utf-8")
            for marker in markers:
                self.assertIn(marker, text, f"{name} lacks {marker}")

    def test_templates_contain_no_company_policy(self):
        text = "\n".join(path.read_text(encoding="utf-8") for path in TEMPLATES.rglob("*.md"))
        self.assertNotIn("BFI", text)


if __name__ == "__main__":
    unittest.main()
