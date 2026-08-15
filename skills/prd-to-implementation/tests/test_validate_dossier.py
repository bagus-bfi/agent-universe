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

    def test_aligned_trd_requires_alignment_report(self):
        with tempfile.TemporaryDirectory() as directory:
            revision = build_dossier(Path(directory), trd_alignment="ALIGNED")
            (revision / "12-trd-alignment.md").unlink()
            self.assertIn("MISSING_TRD_ALIGNMENT_REPORT", self.codes(revision))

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
