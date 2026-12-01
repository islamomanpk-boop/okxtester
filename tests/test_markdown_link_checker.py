import tempfile
import unittest
from pathlib import Path
from scripts.check_markdown_links import audit, scan_markdown_file

class MarkdownLinkCheckerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "docs").mkdir()
        (self.root / "docs" / "target.md").write_text("# Target Heading\n", encoding="utf-8")
        for name, heading in [
            ("PROJECT_CONTROL_CENTER_V1.md", "Control"),
            ("PROJECT_RESEARCH_REGISTER_V1.md", "Register"),
            ("RESEARCH_GOVERNANCE_RULES_V1.md", "Rules"),
        ]:
            (self.root / "docs" / name).write_text(f"# {heading}\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def scan(self, text):
        source = self.root / "docs" / "source.md"
        source.write_text(text, encoding="utf-8")
        return scan_markdown_file(source, self.root)

    def test_existing_relative_link(self):
        self.assertEqual(self.scan("[target](target.md)\n"), [])

    def test_missing_relative_link(self):
        findings = self.scan("[missing](missing.md)\n")
        self.assertEqual(findings[0].reason, "local target does not exist")

    def test_external_link_ignored(self):
        self.assertEqual(self.scan("[web](https://example.com) [mail](mailto:a@b.com)\n"), [])

    def test_fenced_code_ignored(self):
        self.assertEqual(self.scan("~~~md\n[bad](missing.md)\n~~~\n"), [])

    def test_root_escape_reported(self):
        self.assertEqual(self.scan("[escape](../../outside.md)\n")[0].reason, "path escapes repository root")

    def test_missing_required_document(self):
        (self.root / "docs" / "PROJECT_RESEARCH_REGISTER_V1.md").unlink()
        _, missing, scanned = audit(self.root, ["docs"])
        self.assertIn("docs/PROJECT_RESEARCH_REGISTER_V1.md", missing)
        self.assertGreaterEqual(scanned, 2)

    def test_percent_encoded_path(self):
        (self.root / "docs" / "space name.md").write_text("# Space\n", encoding="utf-8")
        self.assertEqual(self.scan("[space](space%20name.md)\n"), [])

    def test_reference_link_case_insensitive(self):
        self.assertEqual(self.scan("[Guide][main ref]\n\n[Main Ref]: target.md\n"), [])

    def test_shortcut_reference_link(self):
        self.assertEqual(self.scan("[target]\n\n[target]: target.md\n"), [])

    def test_missing_heading_fragment(self):
        findings = self.scan("[bad](target.md#missing-heading)\n")
        self.assertEqual(findings[0].reason, "heading fragment does not exist")

    def test_valid_heading_fragment(self):
        self.assertEqual(self.scan("[good](target.md#target-heading)\n"), [])

    def test_duplicate_heading_slug(self):
        (self.root / "docs" / "target.md").write_text("# Repeat\n# Repeat\n", encoding="utf-8")
        self.assertEqual(self.scan("[second](target.md#repeat-1)\n"), [])

    def test_same_file_fragment(self):
        self.assertEqual(self.scan("# My Section\n[anchor](#my-section)\n"), [])

    def test_explicit_html_id(self):
        (self.root / "docs" / "target.md").write_text('<a id="custom-anchor"></a>\n', encoding="utf-8")
        self.assertEqual(self.scan("[custom](target.md#custom-anchor)\n"), [])

if __name__ == "__main__":
    unittest.main()
