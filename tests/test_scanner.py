from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from maintainer_lens.scanner import scan_repository


class ScannerTests(TestCase):
    def test_detects_core_files(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("# Demo\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT\n", encoding="utf-8")
            (root / ".github" / "workflows").mkdir(parents=True)
            (root / ".github" / "workflows" / "tests.yml").write_text("name: Tests\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_demo.py").write_text("def test_demo(): pass\n", encoding="utf-8")

            snapshot = scan_repository(root, project_name="demo")

        evidence = {item.key: item for item in snapshot.evidence}
        self.assertEqual(snapshot.project_name, "demo")
        self.assertTrue(evidence["readme"].present)
        self.assertTrue(evidence["license"].present)
        self.assertTrue(evidence["ci"].present)
        self.assertTrue(evidence["tests"].present)

    def test_missing_files_are_reported(self):
        with TemporaryDirectory() as temp:
            snapshot = scan_repository(temp)

        evidence = {item.key: item for item in snapshot.evidence}
        self.assertEqual(evidence["security"].status, "missing")
        self.assertEqual(evidence["package_manifest"].status, "missing")
