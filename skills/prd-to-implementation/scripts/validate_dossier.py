"""Mechanical validation for PRD-to-implementation dossier revisions."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from dossier_common import Entity, extract_ids, parse_field, split_entity_sections


BASE_FILES = {
    "00-source-manifest.md",
    "01-feature-summary.md",
    "02-user-stories.md",
    "03-requirements.md",
    "04-product-questions.md",
    "05-repository-analysis.md",
    "06-test-plan.md",
    "07-validation-scripts.md",
    "08-technical-plan.md",
    "11-readiness-report.md",
}
READY_FILES = {
    "09-memory.md",
    "10-execution-prompt.md",
    "execution/inline-prompt.md",
    "execution/subagent-driven-prompt.md",
    "tasks-index.md",
}
DEFINITION_FILES = {
    "FSD": ("01-feature-summary.md",),
    "TRD": ("12-trd-alignment.md",),
    "ALIGN": ("12-trd-alignment.md",),
    "US": ("02-user-stories.md",),
    "AC": ("02-user-stories.md",),
    "REQ": ("03-requirements.md",),
    "Q": ("04-product-questions.md",),
    "TEST": ("06-test-plan.md",),
    "DEC": ("08-technical-plan.md",),
}

VALID_READINESS = {"BLOCKED", "PROVISIONAL", "READY_FOR_EXECUTION"}
VALID_TRD_ALIGNMENT = {"ALIGNED", "MINOR_GAPS", "MISALIGNED", "BLOCKED"}
REQUIRED_TECHNICAL_SECTIONS = {
    "current state",
    "proposed architecture",
    "api and event contracts",
    "field dictionary",
    "security",
    "observability",
    "data, migration, rollout, and rollback",
    "implementation map",
}
EXECUTION_CONTRACT_PATHS = {
    "09-memory.md",
    "tasks-index.md",
    "08-technical-plan.md",
    "06-test-plan.md",
    "11-readiness-report.md",
}


@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    path: str
    message: str


def validate_dossier(revision: Path) -> list[Issue]:
    """Return deterministic errors for a generated dossier revision."""
    if not revision.is_dir():
        return [_issue("MISSING_BASE_ARTIFACT", revision, "revision directory does not exist")]

    issues: list[Issue] = []
    for relative_path in sorted(BASE_FILES):
        if not (revision / relative_path).is_file():
            issues.append(_issue("MISSING_BASE_ARTIFACT", revision / relative_path, "required baseline artifact is missing"))

    manifest_path = revision / "00-source-manifest.md"
    manifest = _read(manifest_path)
    readiness = (parse_field(manifest, "Readiness") or "").upper()
    if readiness not in VALID_READINESS:
        issues.append(_issue("INVALID_READINESS", manifest_path, "readiness must be BLOCKED, PROVISIONAL, or READY_FOR_EXECUTION"))

    trd_supplied = (parse_field(manifest, "TRD supplied") or "No").casefold() == "yes"
    trd_alignment = (parse_field(manifest, "TRD alignment status") or "").upper()
    alignment_path = revision / "12-trd-alignment.md"
    if trd_supplied:
        if not alignment_path.is_file():
            issues.append(_issue("MISSING_TRD_ALIGNMENT_REPORT", alignment_path, "a supplied TRD requires an alignment report"))
        if trd_alignment not in VALID_TRD_ALIGNMENT:
            issues.append(_issue("INVALID_TRD_ALIGNMENT", manifest_path, "TRD alignment must be ALIGNED, MINOR_GAPS, MISALIGNED, or BLOCKED"))
        elif readiness == "READY_FOR_EXECUTION" and trd_alignment == "MINOR_GAPS":
            issues.append(_issue("TRD_MINOR_GAP_READY", manifest_path, "MINOR_GAPS cannot be READY_FOR_EXECUTION"))
        elif readiness == "READY_FOR_EXECUTION" and trd_alignment in {"MISALIGNED", "BLOCKED"}:
            issues.append(_issue("TRD_MISALIGNMENT_READY", manifest_path, f"{trd_alignment} cannot be READY_FOR_EXECUTION"))

    is_ready = readiness == "READY_FOR_EXECUTION"
    task_paths = sorted((revision / "tasks").glob("TASK-*.md")) if (revision / "tasks").is_dir() else []
    if is_ready:
        legacy_task_index = revision / "tasks" / "index.md"
        if legacy_task_index.is_file():
            issues.append(
                _issue(
                    "UNEXPECTED_TASK_INDEX_PATH",
                    legacy_task_index,
                    "the canonical task index must be at the revision root as tasks-index.md",
                )
            )
        for relative_path in sorted(READY_FILES):
            if not (revision / relative_path).is_file():
                issues.append(_issue("MISSING_READY_ARTIFACT", revision / relative_path, "required execution artifact is missing"))
        for relative_path in ("execution/inline-prompt.md", "execution/subagent-driven-prompt.md"):
            if not (revision / relative_path).is_file():
                issues.append(_issue("MISSING_EXECUTION_MODE_ARTIFACT", revision / relative_path, "required execution-mode launch prompt is missing"))
        if not task_paths:
            issues.append(_issue("MISSING_READY_ARTIFACT", revision / "tasks", "at least one task file is required for a ready revision"))
    elif _has_execution_artifacts(revision, task_paths):
        issues.append(_issue("UNEXPECTED_EXECUTION_ARTIFACT", revision, "blocked or provisional revisions must not contain execution artifacts"))

    entities = _collect_entities(revision, task_paths)
    definitions = _definitions(entities)
    issues.extend(_duplicate_issues(definitions))
    issues.extend(_unknown_reference_issues(revision, definitions))

    if is_ready and "FSD-001" not in definitions:
        issues.append(_issue("MISSING_SELECTED_FSD", revision / "01-feature-summary.md", "ready revision lacks selected FSD-001 definition"))

    requirements = _entities_with_prefix(entities, "REQ")
    tests = _entities_with_prefix(entities, "TEST")
    tasks = _entities_with_prefix(entities, "TASK")
    issues.extend(_requirement_issues(requirements, tests, tasks, is_ready))
    issues.extend(_question_issues(_entities_with_prefix(entities, "Q"), is_ready))
    issues.extend(_test_completeness_issues(tests))
    if is_ready:
        issues.extend(_task_completeness_issues(tasks))
        issues.extend(_technical_section_issues(revision / "08-technical-plan.md"))
        issues.extend(_execution_issues(revision))
        issues.extend(_task_graph_issues(tasks, definitions))

    return sorted(issues, key=lambda item: (item.severity, item.code, item.path, item.message))


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _issue(code: str, path: Path, message: str) -> Issue:
    return Issue("ERROR", code, str(path), message)


def _has_execution_artifacts(revision: Path, task_paths: list[Path]) -> bool:
    return bool(task_paths) or any((revision / relative_path).exists() for relative_path in READY_FILES)


def _collect_entities(revision: Path, task_paths: list[Path]) -> list[Entity]:
    paths = {revision / relative for relatives in DEFINITION_FILES.values() for relative in relatives}
    paths.update(task_paths)
    return [entity for path in sorted(paths) if path.is_file() for entity in split_entity_sections(path)]


def _definitions(entities: list[Entity]) -> dict[str, list[Entity]]:
    definitions: dict[str, list[Entity]] = {}
    for entity in entities:
        prefix = entity.entity_id.split("-", 1)[0]
        expected_paths = DEFINITION_FILES.get(prefix, ())
        if prefix == "TASK" or entity.path.name in expected_paths:
            definitions.setdefault(entity.entity_id, []).append(entity)
    return definitions


def _duplicate_issues(definitions: dict[str, list[Entity]]) -> list[Issue]:
    return [
        _issue("DUPLICATE_ID", entity.path, f"{entity_id} has more than one definition")
        for entity_id, entities in definitions.items()
        if len(entities) > 1
        for entity in entities[1:]
    ]


def _unknown_reference_issues(revision: Path, definitions: dict[str, list[Entity]]) -> list[Issue]:
    issues: list[Issue] = []
    for path in sorted(revision.rglob("*.md")):
        for entity_id in sorted(extract_ids(_read(path)) - definitions.keys()):
            issues.append(_issue("UNKNOWN_REFERENCE", path, f"{entity_id} has no definition"))
    return issues


def _entities_with_prefix(entities: list[Entity], prefix: str) -> list[Entity]:
    return [entity for entity in entities if entity.entity_id.startswith(f"{prefix}-")]


def _requirement_issues(requirements: list[Entity], tests: list[Entity], tasks: list[Entity], is_ready: bool) -> list[Issue]:
    issues: list[Issue] = []
    test_references = _referenced_ids(tests)
    task_references = _referenced_ids(tasks)
    for requirement in requirements:
        source = parse_field(requirement.body, "Source") or ""
        if not _is_allowed_requirement_source(source):
            issues.append(_issue("REQUIREMENT_WITHOUT_SOURCE", requirement.path, f"{requirement.entity_id} lacks an approved source"))
        if requirement.entity_id not in test_references:
            issues.append(_issue("UNCOVERED_REQUIREMENT_TEST", requirement.path, f"{requirement.entity_id} has no test coverage"))
        if is_ready and requirement.entity_id not in task_references:
            issues.append(_issue("UNCOVERED_REQUIREMENT_TASK", requirement.path, f"{requirement.entity_id} has no task coverage"))
    return issues


def _is_allowed_requirement_source(source: str) -> bool:
    normalized = source.casefold()
    return (normalized.startswith("http") and "atlassian" in normalized) or "approved-decisions.md#" in normalized


def _referenced_ids(entities: list[Entity]) -> set[str]:
    return {entity_id for entity in entities for entity_id in extract_ids(entity.body)}


def _question_issues(questions: list[Entity], is_ready: bool) -> list[Issue]:
    if not is_ready:
        return []
    return [
        _issue("OPEN_MATERIAL_QUESTION", question.path, f"{question.entity_id} is an open {severity} question")
        for question in questions
        if (parse_field(question.body, "Status") or "").casefold() == "open"
        and (severity := (parse_field(question.body, "Severity") or "").casefold()) in {"blocker", "major"}
    ]


def _test_completeness_issues(tests: list[Entity]) -> list[Issue]:
    required_fields = ("Requirements", "Acceptance criteria", "Input", "Expected result", "Assertions", "Cleanup")
    return [
        _issue("INCOMPLETE_TEST_CASE", test.path, f"{test.entity_id} lacks required test-case fields")
        for test in tests
        if any(not parse_field(test.body, field) for field in required_fields)
    ]


def _task_completeness_issues(tasks: list[Entity]) -> list[Issue]:
    required_fields = ("Requirements", "Dependencies", "Owned paths", "Verification", "Acceptance criteria", "Escalate when")
    return [
        _issue("INCOMPLETE_TASK", task.path, f"{task.entity_id} lacks required task fields")
        for task in tasks
        if any(not parse_field(task.body, field) for field in required_fields)
    ]


def _technical_section_issues(path: Path) -> list[Issue]:
    headings = {line[2:].strip().casefold() for line in _read(path).splitlines() if line.startswith("## ")}
    if REQUIRED_TECHNICAL_SECTIONS.issubset(headings):
        return []
    missing = ", ".join(sorted(REQUIRED_TECHNICAL_SECTIONS - headings))
    return [_issue("MISSING_TECHNICAL_SECTION", path, f"missing technical-plan section(s): {missing}")]


def _execution_issues(revision: Path) -> list[Issue]:
    issues: list[Issue] = []
    prompt_path = revision / "10-execution-prompt.md"
    prompt = _read(prompt_path)
    prompt_references = _path_mentions(prompt)
    for relative_path in sorted(EXECUTION_CONTRACT_PATHS - prompt_references):
        issues.append(_issue("MISSING_EXECUTION_REFERENCE", prompt_path, f"required-reading path is not mentioned: {relative_path}"))
    for relative_path in sorted(prompt_references):
        if not (revision / relative_path).is_file():
            issues.append(_issue("MISSING_EXECUTION_REFERENCE", prompt_path, f"required-reading path is absent: {relative_path}"))

    mode_paths = [revision / "execution/inline-prompt.md", revision / "execution/subagent-driven-prompt.md"]
    if all(path.is_file() for path in mode_paths):
        references = [_path_mentions(_read(path)) for path in mode_paths]
        if references[0] != references[1] or any(reference != EXECUTION_CONTRACT_PATHS for reference in references):
            issues.append(_issue("EXECUTION_MODE_REFERENCE_MISMATCH", revision / "execution", "launch prompts must reference the same complete shared execution contract"))
    return issues


def _path_mentions(text: str) -> set[str]:
    return {path for path in EXECUTION_CONTRACT_PATHS if path in text}


def _task_graph_issues(tasks: list[Entity], definitions: dict[str, list[Entity]]) -> list[Issue]:
    issues: list[Issue] = []
    dependencies = {task.entity_id: extract_ids(parse_field(task.body, "Dependencies") or "") for task in tasks}
    task_ids = {entity_id for entity_id in definitions if entity_id.startswith("TASK-")}
    for task_id, dependency_ids in dependencies.items():
        for dependency_id in sorted(dependency_ids):
            if dependency_id not in task_ids:
                task = next(task for task in tasks if task.entity_id == task_id)
                issues.append(_issue("UNKNOWN_TASK_DEPENDENCY", task.path, f"{task_id} depends on undefined {dependency_id}"))
    if _has_cycle(dependencies):
        issues.append(_issue("TASK_CYCLE", Path("tasks"), "task dependency graph contains a cycle"))
    return issues


def _has_cycle(dependencies: dict[str, set[str]]) -> bool:
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> bool:
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        if any(dependency in dependencies and visit(dependency) for dependency in dependencies[node]):
            return True
        visiting.remove(node)
        visited.add(node)
        return False

    return any(visit(node) for node in dependencies)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a PRD implementation dossier revision")
    parser.add_argument("revision", type=Path)
    args = parser.parse_args(argv)
    issues = validate_dossier(args.revision)
    for issue in issues:
        print(f"{issue.severity} [{issue.code}] {issue.path}: {issue.message}")
    errors = [item for item in issues if item.severity == "ERROR"]
    if errors:
        print(f"FAIL: {len(errors)} error(s)")
        return 1
    print("PASS: dossier is mechanically valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
