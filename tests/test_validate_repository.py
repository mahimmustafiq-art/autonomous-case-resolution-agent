import tempfile
import unittest
from pathlib import Path

from scripts.validate_repository import slugify_heading, validate_diagrams, validate_links


class ValidateRepositoryTests(unittest.TestCase):
    def test_slugify_heading(self):
        self.assertEqual(slugify_heading("A `Code` & Heading!"), "a-code-heading")

    def test_validate_links_accepts_relative_file_and_heading(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "target.md").write_text("# A Heading\n", encoding="utf-8")
            (root / "README.md").write_text("[file](target.md) [section](target.md#a-heading)\n", encoding="utf-8")
            self.assertEqual(validate_links(root), [])

    def test_validate_links_reports_missing_file_and_heading(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("[missing](no.md) [section](README.md#no-heading)\n", encoding="utf-8")
            errors = validate_links(root)
            self.assertEqual(len(errors), 2)
            self.assertTrue(any("missing link target" in error for error in errors))
            self.assertTrue(any("missing heading" in error for error in errors))

    def test_validate_diagrams_reports_missing_asset_and_bad_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "workflow-01-Example.mmd").write_text("sequenceDiagram\n", encoding="utf-8")
            errors = validate_diagrams(root)
            self.assertTrue(any("Expected workflow diagram numbers" in error for error in errors))
            self.assertTrue(any("Missing diagram asset" in error for error in errors))
            self.assertTrue(any("No supported flowchart declaration" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
