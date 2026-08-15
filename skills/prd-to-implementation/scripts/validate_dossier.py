"""Mechanical validation for PRD-to-implementation dossier revisions."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import urlparse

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
TRD_ALIGNMENT_RANK = {
    "ALIGNED": 0,
    "MINOR_GAPS": 1,
    "MISALIGNED": 2,
    "BLOCKED": 3,
}
TRD_COMPARISON_AREAS = {
    "functional",
    "interface",
    "data",
    "security",
    "non-functional",
    "operational",
    "repository",
}
TRD_REPORT_SECTIONS = {
    "comparison matrix",
    "aligned areas",
    "minor gaps",
    "material conflicts",
    "repository conflicts",
    "inaccessible evidence",
    "assumptions",
    "questions",
    "downstream impact",
    "recommendations",
}
EXECUTION_ARTIFACT_FILENAMES = {
    "09-memory.md",
    "10-execution-prompt.md",
    "tasks-index.md",
    "inline-prompt.md",
    "subagent-driven-prompt.md",
    "subagent-prompt.md",
    "task.md",
}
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

    readiness_report_path = revision / "11-readiness-report.md"
    if readiness_report_path.is_file():
        report_readiness = (parse_field(_read(readiness_report_path), "Readiness") or "").upper()
        if report_readiness != readiness:
            issues.append(
                _issue(
                    "READINESS_STATUS_MISMATCH",
                    readiness_report_path,
                    "readiness report status must match the source manifest",
                )
            )

    trd_declaration = (parse_field(manifest, "TRD supplied") or "").casefold()
    trd_in_sources = _has_supplied_trd_source(manifest)
    trd_declared = trd_declaration == "yes"
    if trd_in_sources != trd_declared:
        issues.append(
            _issue(
                "TRD_SOURCE_DECLARATION_MISMATCH",
                manifest_path,
                "the TRD source row and TRD supplied declaration must agree",
            )
        )
    trd_supplied = trd_in_sources or trd_declared
    trd_alignment = (parse_field(manifest, "TRD alignment status") or "").upper()
    effective_trd_alignment = trd_alignment
    alignment_path = revision / "12-trd-alignment.md"
    if trd_supplied:
        if not alignment_path.is_file():
            issues.append(_issue("MISSING_TRD_ALIGNMENT_REPORT", alignment_path, "a supplied TRD requires an alignment report"))
        if trd_alignment not in VALID_TRD_ALIGNMENT:
            issues.append(_issue("INVALID_TRD_ALIGNMENT", manifest_path, "TRD alignment must be ALIGNED, MINOR_GAPS, MISALIGNED, or BLOCKED"))
        if trd_alignment in VALID_TRD_ALIGNMENT and alignment_path.is_file():
            issues.extend(_trd_alignment_report_issues(alignment_path, trd_alignment))
            detail_statuses, details_consistent = _trd_detail_statuses(
                alignment_path, _read(alignment_path)
            )
            if details_consistent and detail_statuses:
                effective_trd_alignment = max(
                    detail_statuses, key=TRD_ALIGNMENT_RANK.__getitem__
                )
        if readiness == "READY_FOR_EXECUTION" and effective_trd_alignment == "MINOR_GAPS":
            issues.append(_issue("TRD_MINOR_GAP_READY", manifest_path, "MINOR_GAPS cannot be READY_FOR_EXECUTION"))
        elif readiness == "READY_FOR_EXECUTION" and effective_trd_alignment in {"MISALIGNED", "BLOCKED"}:
            issues.append(_issue("TRD_MISALIGNMENT_READY", manifest_path, f"{effective_trd_alignment} cannot be READY_FOR_EXECUTION"))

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

    selected_fsd = parse_field(manifest, "Selected FSD") or ""
    if is_ready and (
        re.fullmatch(r"FSD-\d{3}", selected_fsd) is None
        or selected_fsd not in definitions
    ):
        issues.append(
            _issue(
                "MISSING_SELECTED_FSD",
                revision / "01-feature-summary.md",
                "ready revision requires one concrete selected FSD ID with a matching definition",
            )
        )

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
    return bool(task_paths) or any(_is_execution_artifact(path, revision) for path in revision.rglob("*.md"))


def _is_execution_artifact(path: Path, revision: Path) -> bool:
    relative_parts = tuple(part.casefold() for part in path.relative_to(revision).parts)
    in_execution_directory = bool(relative_parts) and relative_parts[0] in {"execution", "tasks"}
    in_subagent_directory = relative_parts[:2] == ("agents", "subagents")
    filename = path.name.casefold()
    stem = path.stem.casefold()
    return (
        in_execution_directory
        or in_subagent_directory
        or filename in EXECUTION_ARTIFACT_FILENAMES
        or "memory" in stem
        or "prompt" in stem
        or stem == "task"
        or stem.startswith("task-")
        or stem.startswith("task_")
    )


def _has_supplied_trd_source(manifest: str) -> bool:
    for row in _markdown_table_rows(manifest, "product sources"):
        if row and row[0].casefold().startswith("trd"):
            return any(_is_supplied_source_value(value) for value in row[1:-1])
    return False


def _is_supplied_source_value(value: str) -> bool:
    normalized = value.strip().casefold()
    return bool(normalized) and normalized not in {"none", "n/a", "not applicable", "-"} and not (
        normalized.startswith("{{") and normalized.endswith("}}")
    )


def _trd_alignment_report_issues(path: Path, manifest_status: str) -> list[Issue]:
    report = _read(path)
    report_status = (parse_field(report, "Alignment status") or "").upper()
    issues: list[Issue] = []
    if report_status != manifest_status:
        issues.append(
            _issue(
                "TRD_ALIGNMENT_STATUS_MISMATCH",
                path,
                "TRD alignment report status must match the source manifest",
            )
        )
    if not _has_complete_trd_evidence(path, report):
        issues.append(
            _issue(
                "INCOMPLETE_TRD_ALIGNMENT_REPORT",
                path,
                "TRD alignment requires all comparison areas, traceable TRD/ALIGN entities, and cited evidence",
            )
        )
    detail_statuses, details_consistent = _trd_detail_statuses(path, report)
    if details_consistent and detail_statuses:
        derived_status = max(detail_statuses, key=TRD_ALIGNMENT_RANK.__getitem__)
        if report_status != derived_status:
            issues.append(
                _issue(
                    "TRD_INTERNAL_ALIGNMENT_MISMATCH",
                    path,
                    f"alignment report status {report_status or 'missing'} conflicts with detailed status {derived_status}",
                )
            )
    if report_status == "ALIGNED" and _section_has_material_content(report, "material conflicts"):
        issues.append(
            _issue(
                "TRD_INTERNAL_ALIGNMENT_MISMATCH",
                path,
                "an ALIGNED report cannot contain material conflicts",
            )
        )
    return issues


def _has_complete_trd_evidence(path: Path, report: str) -> bool:
    headings = {line[3:].strip().casefold() for line in report.splitlines() if line.startswith("## ")}
    if not TRD_REPORT_SECTIONS.issubset(headings):
        return False

    rows = _markdown_table_rows(report, "comparison matrix")
    if not rows:
        return False
    header, *data_rows = rows
    if len(header) < 9:
        return False
    columns = {name.casefold(): index for index, name in enumerate(header)}
    required_columns = {"area", "trd evidence", "result / status", "source references", "finding ids"}
    if not required_columns.issubset(columns):
        return False
    rows_by_area = {row[0].casefold(): row for row in data_rows if len(row) >= 9}
    if not TRD_COMPARISON_AREAS.issubset(rows_by_area):
        return False
    if any(
        not _has_citation(rows_by_area[area][columns["source references"]])
        for area in TRD_COMPARISON_AREAS
    ):
        return False

    entities = split_entity_sections(path)
    trd_entities = {entity.entity_id: entity for entity in entities if entity.entity_id.startswith("TRD-")}
    align_entities = {entity.entity_id: entity for entity in entities if entity.entity_id.startswith("ALIGN-")}
    if not trd_entities or not align_entities:
        return False

    if any(
        not _has_citation(parse_field(entity.body, "Source") or parse_field(entity.body, "Source page") or "")
        or not _has_citation(parse_field(entity.body, "Source anchor") or "", require_fragment=True)
        for entity in trd_entities.values()
    ):
        return False
    if any(
        not _has_citation(parse_field(entity.body, "Source references") or "")
        or not parse_field(entity.body, "Linked IDs")
        for entity in align_entities.values()
    ):
        return False

    for area in TRD_COMPARISON_AREAS:
        row = rows_by_area[area]
        trd_ids = {entity_id for entity_id in extract_ids(row[columns["trd evidence"]]) if entity_id.startswith("TRD-")}
        finding_ids = _canonical_id_list(row[columns["finding ids"]], "ALIGN")
        if not trd_ids or not trd_ids.issubset(trd_entities) or not finding_ids or not finding_ids.issubset(align_entities):
            return False
        for trd_id in trd_ids:
            trd_links = extract_ids(parse_field(trd_entities[trd_id].body, "Linked IDs") or "")
            for finding_id in finding_ids:
                finding_links = extract_ids(parse_field(align_entities[finding_id].body, "Linked IDs") or "")
                if finding_id not in trd_links or trd_id not in finding_links:
                    return False
    _, details_consistent = _trd_detail_statuses(path, report)
    return details_consistent


def _trd_detail_statuses(path: Path, report: str) -> tuple[set[str], bool]:
    """Return detailed statuses and whether matrix/finding classifications agree."""
    rows = _markdown_table_rows(report, "comparison matrix")
    if not rows:
        return set(), False
    header, *data_rows = rows
    columns = {name.casefold(): index for index, name in enumerate(header)}
    if not {"area", "result / status", "finding ids"}.issubset(columns):
        return set(), False

    rows_by_area = {
        row[columns["area"]].casefold(): row
        for row in data_rows
        if len(row) > max(columns.values())
    }
    if not TRD_COMPARISON_AREAS.issubset(rows_by_area):
        return set(), False

    align_entities = {
        entity.entity_id: entity
        for entity in split_entity_sections(path)
        if entity.entity_id.startswith("ALIGN-")
    }
    if not align_entities:
        return set(), False

    statuses: set[str] = set()
    referenced_findings: set[str] = set()
    for area in TRD_COMPARISON_AREAS:
        row = rows_by_area[area]
        row_status = row[columns["result / status"]].strip().upper()
        finding_ids = _canonical_id_list(row[columns["finding ids"]], "ALIGN")
        if row_status not in VALID_TRD_ALIGNMENT or not finding_ids:
            return set(), False
        statuses.add(row_status)
        referenced_findings.update(finding_ids)
        for finding_id in finding_ids:
            entity = align_entities.get(finding_id)
            finding_status = (
                (parse_field(entity.body, "Finding status") or "").upper()
                if entity
                else ""
            )
            if finding_status not in VALID_TRD_ALIGNMENT or finding_status != row_status:
                return set(), False
            statuses.add(finding_status)

    if referenced_findings != set(align_entities):
        return set(), False
    return statuses, True


def _section_has_material_content(text: str, section_title: str) -> bool:
    content = _section_body(text, section_title)
    normalized = re.sub(r"[\s`*_#.:;-]+", " ", content).strip().casefold()
    return normalized not in {
        "",
        "none",
        "n a",
        "not applicable",
        "no conflicts",
        "no material conflicts",
    }


def _canonical_id_list(value: str, prefix: str) -> set[str]:
    tokens = [token.strip() for token in re.split(r"[,;]", value) if token.strip()]
    pattern = re.compile(rf"{re.escape(prefix)}-\d{{3}}")
    if not tokens or any(pattern.fullmatch(token) is None for token in tokens):
        return set()
    return set(tokens)


def _has_citation(value: str, *, require_fragment: bool = False) -> bool:
    if not value.strip() or "{{" in value or "}}" in value:
        return False
    for candidate in re.findall(r"https?://[^\s)>\]]+", value):
        parsed = urlparse(candidate.rstrip(".,;"))
        if parsed.scheme in {"http", "https"} and parsed.netloc and (not require_fragment or parsed.fragment):
            return True
    return False


def _markdown_table_rows(text: str, section_title: str) -> list[list[str]]:
    section = _section_body(text, section_title)
    rows: list[list[str]] = []
    for line in section.splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if cells and all(set(cell) <= {"-", ":"} for cell in cells):
            continue
        rows.append(cells)
    return rows


def _section_body(text: str, section_title: str) -> str:
    lines = text.splitlines()
    target = f"## {section_title}".casefold()
    start = next((index + 1 for index, line in enumerate(lines) if line.strip().casefold() == target), None)
    if start is None:
        return ""
    end = next((index for index in range(start, len(lines)) if lines[index].startswith("## ")), len(lines))
    return "\n".join(lines[start:end])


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
