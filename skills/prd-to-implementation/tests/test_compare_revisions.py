from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
from compare_revisions import compare_revisions
from fixture_factory import build_dossier


class CompareRevisionTests(unittest.TestCase):
    def test_reports_added_removed_modified_and_moved_entities(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = build_dossier(root / "old")
            new = build_dossier(root / "new")
            requirements = new / "03-requirements.md"
            text = requirements.read_text(encoding="utf-8")
            text = text.replace("REQ-001: Accept application", "REQ-001: Accept verified application")
            text = text.replace("**User stories:** US-001", "**User stories:** US-002", 1)
            text = text.replace("## REQ-002:", "## REQ-003:")
            requirements.write_text(text, encoding="utf-8")
            delta = compare_revisions(old, new)
        self.assertIn("REQ-003", delta["added"])
        self.assertIn("REQ-002", delta["removed"])
        self.assertIn("REQ-001", delta["modified"])
        self.assertIn("REQ-001", delta["moved"])

    def test_unchanged_entities_are_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = build_dossier(root / "old")
            new = build_dossier(root / "new")
            delta = compare_revisions(old, new)
        self.assertIn("REQ-001", delta["unchanged"])

    def test_revision_bookkeeping_does_not_change_source_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = build_dossier(root / "old")
            new = build_dossier(root / "new")
            manifest = new / "00-source-manifest.md"
            text = manifest.read_text(encoding="utf-8")
            text = text.replace("**Revision:** v001", "**Revision:** v002")
            text = text.replace("**Readiness:** READY_FOR_EXECUTION", "**Readiness:** PROVISIONAL")
            text = text.replace("**Skill version:** 1.0.0", "**Skill version:** 1.1.0")
            text = text.replace("**Previous revision:** None", "**Previous revision:** v001")
            text = text.replace("**Generated at:** 2026-08-15T00:00:00Z", "**Generated at:** 2026-08-16T00:00:00Z")
            manifest.write_text(text, encoding="utf-8")
            delta = compare_revisions(old, new)
        self.assertFalse(delta["source_metadata_changed"])

    def test_source_fingerprint_change_changes_source_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = build_dossier(root / "old")
            new = build_dossier(root / "new")
            manifest = new / "00-source-manifest.md"
            manifest.write_text(
                manifest.read_text(encoding="utf-8").replace("| fsd-hash |", "| fsd-hash-v2 |"),
                encoding="utf-8",
            )
            delta = compare_revisions(old, new)
        self.assertTrue(delta["source_metadata_changed"])

    def test_trd_and_alignment_changes_are_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = build_dossier(root / "old", trd_alignment="ALIGNED")
            new = build_dossier(root / "new", trd_alignment="MINOR_GAPS")
            alignment = new / "12-trd-alignment.md"
            alignment.write_text(
                alignment.read_text(encoding="utf-8").replace("ALIGN-001:", "ALIGN-002:"),
                encoding="utf-8",
            )
            delta = compare_revisions(old, new)
        self.assertIn("TRD-001", delta["unchanged"])
        self.assertIn("ALIGN-001", delta["removed"])
        self.assertIn("ALIGN-002", delta["added"])
        self.assertTrue(delta["source_metadata_changed"])


if __name__ == "__main__":
    unittest.main()
