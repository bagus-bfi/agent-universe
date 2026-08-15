from pathlib import Path
import unittest


README = Path(__file__).resolve().parents[3] / "README.md"


class ReadmeContractTests(unittest.TestCase):
    def test_readme_documents_product_and_trd_invocation_for_both_agents(self):
        text = README.read_text(encoding="utf-8")
        for marker in (
            "## Install in Codex",
            "## Install in Claude Code",
            "FSD or PRD",
            "optional TRD Architecture",
            "Atlassian MCP",
            "TRD-only",
            "12-trd-alignment.md",
            "without execution artifacts",
            "aligned TRD",
        ):
            self.assertIn(marker, text)

        self.assertNotIn("currently specified and planned but not yet implemented", text)


if __name__ == "__main__":
    unittest.main()
