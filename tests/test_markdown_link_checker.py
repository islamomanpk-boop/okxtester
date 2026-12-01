import tempfile
import unittest
from pathlib import Path

from scripts.check_markdown_links import audit, scan_markdown_file


class MarkdownLinkCheckerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "docs").mkdir()
        (self.root / "docs" / "target.md").write_text("# Target\n", encoding="utf-8")
        (self.root / "docs" / "PROJECT_CONTROL_CENTER_V1.md").write_text("# Control\n", encoding="utf-8")
        (self.root / "docs" / "PROJECT_RESEARCH_REGISTER_V1.md").write_text("# Register\n", encoding="utf-8")
        (self.root / "docs" / "RESEARCH_GOVERNANCE_RULES_V1.md").write_text("# Rules\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_existing_relative_markdown_link_passes(self):
        source = self.root / "docs" / "source.md"
        source.write_text("[target](target.md)\n", encoding="utf-8")
        self.assertEqual(scan_markdown_file(source, self.root), [])

    def test_missing_relative_link_is_reported(self):
        source = self.root / "docs" / "source.md"
        source.write_text("[missing](missing.md)\n", encoding="utf-8")
        findings = scan_markdown_file(source, self.root)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].reason, "local target does not exist")

    def test_external_and_fragment_links_are_ignored(self):
        source = self.root / "docs" / "source.md"
        source.write_text("[web](https://example.com) [anchor](#part) [mail](mailto:a@b.com)\n", encoding="utf-8")
        self.assertEqual(scan_markdown_file(source, self.root), [])

    def test_links_inside_fenced_code_are_ignored(self):
        source = self.root / "docs" / "source.md"
        source.write_text("```md\n[example](not-real.md)\n```\n", encoding="utf-8")
        self.assertEqual(scan_markdown_file(source, self.root), [])

    def test_repository_root_escape_is_reported(self):
        source = self.root / "docs" / "source.md"
        source.write_text("[escape](../../outside.md)\n", encoding="utf-8")
        findings = scan_markdown_file(source, self.root)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].reason, "path escapes repository root")

    def test_missing_required_control_document_is_reported(self):
        (self.root / "docs" / "PROJECT_RESEARCH_REGISTER_V1.md").unlink()
        findings, missing, scanned = audit(self.root, ["docs"])
        self.assertIn("docs/PROJECT_RESEARCH_REGISTER_V1.md", missing)
        self.assertGreaterEqual(scanned, 2)

    def test_percent_encoded_path_is_resolved(self):
        (self.root / "docs" / "space name.md").write_text("# Space\n", encoding="utf-8")
        source = self.root / "docs" / "source.md"
        source.write_text("[space](space%20name.md)\n", encoding="utf-8")
        self.assertEqual(scan_markdown_file(source, self.root), [])


if __name__ == "__main__":
    unittest.main()
