from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from dossier_common import extract_ids, normalize_body, parse_field, split_entity_sections


class DossierCommonTests(unittest.TestCase):
    def test_splits_entities_and_fields(self):
        text = """# Requirements
## REQ-001: Create application
**Source:** https://example.atlassian.net/wiki/spaces/P/pages/10
**User stories:** US-001
The system accepts a valid application.
## REQ-002: Reject duplicate
**Source:** inputs/approved-decisions.md#duplicate-policy
**User stories:** US-001
The system rejects an idempotency-key replay.
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "03-requirements.md"
            path.write_text(text, encoding="utf-8")
            entities = split_entity_sections(path)
        self.assertEqual([item.entity_id for item in entities], ["REQ-001", "REQ-002"])
        self.assertEqual(entities[0].title, "Create application")
        self.assertEqual(entities[0].fields["Source"], "https://example.atlassian.net/wiki/spaces/P/pages/10")
        self.assertEqual(parse_field(entities[0].body, "source"), entities[0].fields["Source"])

    def test_extracts_supported_ids(self):
        self.assertEqual(
            extract_ids("FSD-001 TRD-001 ALIGN-001 US-001 REQ-002 AC-003 TEST-004 DEC-005 TASK-006 Q-007"),
            {"FSD-001", "TRD-001", "ALIGN-001", "US-001", "REQ-002", "AC-003", "TEST-004", "DEC-005", "TASK-006", "Q-007"},
        )

    def test_normalization_ignores_whitespace_not_meaning(self):
        self.assertEqual(normalize_body("Alpha   beta\n"), "alpha beta")
        self.assertNotEqual(normalize_body("Alpha beta"), normalize_body("Alpha gamma"))


if __name__ == "__main__":
    unittest.main()
