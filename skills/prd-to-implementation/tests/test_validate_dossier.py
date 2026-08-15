from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
from fixture_factory import build_dossier
from validate_dossier import validate_dossier


class ValidateDossierTests(unittest.TestCase):
    def codes(self, revision: Path) -> set[str]:
        return {issue.code for issue in validate_dossier(revision) if issue.severity == "ERROR"}

    def test_ready_fixture_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            self.assertEqual(self.codes(revision), set())

    def test_ready_fixture_uses_root_task_index(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            self.assertTrue((revision / "tasks-index.md").is_file())
            self.assertFalse((revision / "tasks" / "index.md").exists())
            self.assertEqual(self.codes(revision), set())

    def test_nested_task_index_is_not_an_alternate_canonical_path(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            (revision / "tasks-index.md").rename(revision / "tasks" / "index.md")
            self.assertIn("MISSING_READY_ARTIFACT", self.codes(revision))

    def test_ready_revision_rejects_legacy_nested_task_index_alongside_root_index(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            (revision / "tasks" / "index.md").write_text(
                "# Legacy Task Index\n", encoding="utf-8"
            )
            self.assertIn("UNEXPECTED_TASK_INDEX_PATH", self.codes(revision))

    def test_ready_revision_requires_selected_fsd(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            path = revision / "01-feature-summary.md"
            path.write_text(path.read_text().replace("## FSD-001:", "## Removed-FSD-001:"), encoding="utf-8")
            self.assertIn("MISSING_SELECTED_FSD", self.codes(revision))

    def test_ready_revision_rejects_pending_fsd_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            manifest = revision / "00-source-manifest.md"
            manifest.write_text(
                manifest.read_text(encoding="utf-8").replace(
                    "**Selected FSD:** FSD-001",
                    "**Selected FSD:** Pending engineer selection",
                ),
                encoding="utf-8",
            )
            self.assertIn("MISSING_SELECTED_FSD", self.codes(revision))

    def test_ready_revision_selected_fsd_must_resolve_to_its_definition(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            manifest = revision / "00-source-manifest.md"
            manifest.write_text(
                manifest.read_text(encoding="utf-8").replace(
                    "**Selected FSD:** FSD-001", "**Selected FSD:** FSD-002"
                ),
                encoding="utf-8",
            )
            self.assertIn("MISSING_SELECTED_FSD", self.codes(revision))

    def test_ready_revision_accepts_any_concrete_selected_fsd_that_resolves(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            manifest = revision / "00-source-manifest.md"
            manifest.write_text(
                manifest.read_text(encoding="utf-8").replace(
                    "**Selected FSD:** FSD-001", "**Selected FSD:** FSD-002"
                ),
                encoding="utf-8",
            )
            summary = revision / "01-feature-summary.md"
            summary.write_text(
                summary.read_text(encoding="utf-8").replace(
                    "## FSD-001:", "## FSD-002:"
                ),
                encoding="utf-8",
            )
            self.assertEqual(self.codes(revision), set())

    def test_manifest_and_readiness_report_must_match(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            report = revision / "11-readiness-report.md"
            report.write_text(
                report.read_text(encoding="utf-8").replace(
                    "**Readiness:** READY_FOR_EXECUTION", "**Readiness:** BLOCKED"
                ),
                encoding="utf-8",
            )
            self.assertIn("READINESS_STATUS_MISMATCH", self.codes(revision))

    def test_aligned_trd_requires_alignment_report(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            (revision / "12-trd-alignment.md").unlink()
            self.assertIn("MISSING_TRD_ALIGNMENT_REPORT", self.codes(revision))

    def test_trd_source_row_without_declarations_activates_alignment_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            manifest_path = revision / "00-source-manifest.md"
            manifest = manifest_path.read_text(encoding="utf-8")
            manifest = "\n".join(
                line
                for line in manifest.splitlines()
                if not line.startswith("**TRD supplied:")
                and not line.startswith("**TRD alignment status:")
            )
            manifest_path.write_text(manifest, encoding="utf-8")
            codes = self.codes(revision)
            self.assertIn("TRD_SOURCE_DECLARATION_MISMATCH", codes)
            self.assertIn("INVALID_TRD_ALIGNMENT", codes)

    def test_trd_manifest_and_report_status_must_match(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            report.write_text(
                report.read_text(encoding="utf-8").replace(
                    "**Alignment status:** ALIGNED", "**Alignment status:** MISALIGNED", 1
                ),
                encoding="utf-8",
            )
            self.assertIn("TRD_ALIGNMENT_STATUS_MISMATCH", self.codes(revision))

    def test_trd_detailed_misalignment_cannot_hide_behind_aligned_overall_status(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            text = report.read_text(encoding="utf-8")
            text = text.replace(
                "| ALIGNED | no impact |", "| MISALIGNED | material impact |"
            )
            text = text.replace(
                "**Finding status:** ALIGNED", "**Finding status:** MISALIGNED"
            )
            text = text.replace(
                "## Material conflicts\n\nNone.",
                "## Material conflicts\n\nThe TRD omits a required authorization boundary.",
            )
            report.write_text(text, encoding="utf-8")
            codes = self.codes(revision)
            self.assertIn("TRD_INTERNAL_ALIGNMENT_MISMATCH", codes)
            self.assertIn("TRD_MISALIGNMENT_READY", codes)

    def test_trd_matrix_status_must_match_each_linked_finding(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            report.write_text(
                report.read_text(encoding="utf-8").replace(
                    "| ALIGNED | no impact |",
                    "| MINOR_GAPS | minor impact |",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertIn("INCOMPLETE_TRD_ALIGNMENT_REPORT", self.codes(revision))

    def test_aligned_trd_report_cannot_declare_material_conflicts(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            report.write_text(
                report.read_text(encoding="utf-8").replace(
                    "## Material conflicts\n\nNone.",
                    "## Material conflicts\n\nAuthorization behavior conflicts with FSD-001.",
                ),
                encoding="utf-8",
            )
            self.assertIn("TRD_INTERNAL_ALIGNMENT_MISMATCH", self.codes(revision))

    def test_trd_report_requires_all_comparison_areas_and_traceable_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            text = report.read_text(encoding="utf-8")
            text = text.replace(
                "| Repository | FSD-001 | TRD-001 | /workspace/app | ALIGNED | no impact | https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101#repository | adopt | ALIGN-001 |\n",
                "",
            )
            text = text.replace("**Source anchor:** Application architecture", "**Source anchor:**")
            text = text.replace(
                "**Source references:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201#application-architecture",
                "**Source references:**",
            )
            report.write_text(text, encoding="utf-8")
            self.assertIn("INCOMPLETE_TRD_ALIGNMENT_REPORT", self.codes(revision))

    def test_trd_report_rejects_noncanonical_entity_headings(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            text = report.read_text(encoding="utf-8")
            text = text.replace("## TRD-001:", "## TRD-not-stable:")
            text = text.replace("## ALIGN-001:", "## ALIGN-not-stable:")
            report.write_text(text, encoding="utf-8")
            self.assertIn("INCOMPLETE_TRD_ALIGNMENT_REPORT", self.codes(revision))

    def test_trd_report_requires_matrix_finding_ids_to_resolve(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            text = report.read_text(encoding="utf-8")
            text = text.replace("| ALIGN-001 |", "| unresolved-finding |")
            report.write_text(text, encoding="utf-8")
            self.assertIn("INCOMPLETE_TRD_ALIGNMENT_REPORT", self.codes(revision))

    def test_trd_report_requires_bidirectional_trd_finding_links(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            text = report.read_text(encoding="utf-8")
            text = text.replace("**Linked IDs:** ALIGN-001, FSD-001, REQ-001", "**Linked IDs:** FSD-001, REQ-001")
            report.write_text(text, encoding="utf-8")
            self.assertIn("INCOMPLETE_TRD_ALIGNMENT_REPORT", self.codes(revision))

    def test_trd_report_requires_finding_to_link_back_to_matrix_trd(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            text = report.read_text(encoding="utf-8")
            text = text.replace("**Linked IDs:** TRD-001, FSD-001", "**Linked IDs:** FSD-001")
            report.write_text(text, encoding="utf-8")
            self.assertIn("INCOMPLETE_TRD_ALIGNMENT_REPORT", self.codes(revision))

    def test_trd_report_rejects_placeholder_and_non_citation_source_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            report = revision / "12-trd-alignment.md"
            text = report.read_text(encoding="utf-8")
            text = text.replace(
                "https://example.atlassian.net/wiki/spaces/PRODUCT/pages/101#",
                "product-source-",
            )
            text = text.replace(
                "**Source:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201",
                "**Source:** {{TRD_SOURCE}}",
            )
            text = text.replace(
                "**Source anchor:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201#application-architecture",
                "**Source anchor:** Application architecture",
            )
            text = text.replace(
                "**Source references:** https://example.atlassian.net/wiki/spaces/ARCH/pages/201#application-architecture",
                "**Source references:** architecture document",
            )
            report.write_text(text, encoding="utf-8")
            self.assertIn("INCOMPLETE_TRD_ALIGNMENT_REPORT", self.codes(revision))

    def test_minor_trd_gap_cannot_be_ready(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="MINOR_GAPS")
            self.assertIn("TRD_MINOR_GAP_READY", self.codes(revision))

    def test_misaligned_trd_cannot_be_ready(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="MISALIGNED")
            self.assertIn("TRD_MISALIGNMENT_READY", self.codes(revision))

    def test_ready_revision_requires_execution_package(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            (revision / "10-execution-prompt.md").unlink()
            self.assertIn("MISSING_READY_ARTIFACT", self.codes(revision))

    def test_ready_revision_requires_both_execution_modes(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            (revision / "execution" / "subagent-driven-prompt.md").unlink()
            self.assertIn("MISSING_EXECUTION_MODE_ARTIFACT", self.codes(revision))

    def test_execution_chooser_requires_all_required_reading_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            (revision / "10-execution-prompt.md").write_text(
                "# Execution Prompt\n\nChoose inline or sub-agent-driven execution.\n",
                encoding="utf-8",
            )
            self.assertIn("MISSING_EXECUTION_REFERENCE", self.codes(revision))

    def test_execution_modes_require_complete_shared_execution_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            for name in ("inline-prompt.md", "subagent-driven-prompt.md"):
                (revision / "execution" / name).write_text(
                    "Read 09-memory.md and tasks-index.md.\n", encoding="utf-8"
                )
            self.assertIn("EXECUTION_MODE_REFERENCE_MISMATCH", self.codes(revision))

    def test_non_ready_fixtures_do_not_contain_dangling_task_references(self):
        with tempfile.TemporaryDirectory() as directory:
            for readiness in ("PROVISIONAL", "BLOCKED"):
                revision = build_dossier(Path(directory) / readiness, readiness=readiness)
                technical_plan = (revision / "08-technical-plan.md").read_text(encoding="utf-8")
                self.assertNotIn("TASK-", technical_plan)
                self.assertNotIn("UNKNOWN_REFERENCE", self.codes(revision))

    def test_non_ready_revisions_reject_root_and_nested_execution_artifacts(self):
        artifacts = (
            "09-memory.md",
            "10-execution-prompt.md",
            "tasks-index.md",
            "inline-prompt.md",
            "subagent-driven-prompt.md",
            "subagent-prompt.md",
            "task.md",
            "execution/inline-prompt.md",
            "execution/subagent-driven-prompt.md",
            "nested/execution-memory.md",
            "nested/TASK-001-implementation.md",
            "nested/agent-prompt.md",
            "execution/worker.md",
            "tasks/worker.md",
            "agents/subagents/worker.md",
        )
        with tempfile.TemporaryDirectory() as directory:
            for readiness in ("PROVISIONAL", "BLOCKED"):
                for artifact in artifacts:
                    with self.subTest(readiness=readiness, artifact=artifact):
                        revision = build_dossier(Path(directory) / readiness / artifact, readiness=readiness)
                        path = revision / artifact
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_text("execution artifact\n", encoding="utf-8")
                        self.assertIn("UNEXPECTED_EXECUTION_ARTIFACT", self.codes(revision))

    def test_open_major_question_blocks_ready_status(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), open_major=True)
            self.assertIn("OPEN_MATERIAL_QUESTION", self.codes(revision))

    def test_missing_test_coverage_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            path = revision / "06-test-plan.md"
            path.write_text(path.read_text().replace("REQ-002", "REQ-001"), encoding="utf-8")
            self.assertIn("UNCOVERED_REQUIREMENT_TEST", self.codes(revision))

    def test_task_cycle_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), cycle=True)
            self.assertIn("TASK_CYCLE", self.codes(revision))

    def test_incomplete_technical_contract_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            path = revision / "08-technical-plan.md"
            path.write_text(path.read_text().replace("## Field dictionary", "## Removed section"), encoding="utf-8")
            self.assertIn("MISSING_TECHNICAL_SECTION", self.codes(revision))

    def test_incomplete_test_case_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            path = revision / "06-test-plan.md"
            path.write_text(path.read_text().replace("**Assertions:**", "**Removed field:**", 1), encoding="utf-8")
            self.assertIn("INCOMPLETE_TEST_CASE", self.codes(revision))

    def test_incomplete_task_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory))
            path = revision / "tasks" / "TASK-001-accept-application.md"
            path.write_text(path.read_text().replace("**Owned paths:**", "**Removed field:**", 1), encoding="utf-8")
            self.assertIn("INCOMPLETE_TASK", self.codes(revision))


if __name__ == "__main__":
    unittest.main()
