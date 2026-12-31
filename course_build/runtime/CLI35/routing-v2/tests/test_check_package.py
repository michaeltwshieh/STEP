import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_package.py"
SPEC = importlib.util.spec_from_file_location("exam_check_package", SCRIPT)
assert SPEC and SPEC.loader
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


class PackageCheckerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "package"
        self.root.mkdir()
        self.build_fixture()

    def write(self, relative: str, content: str = "fixture\n") -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def build_fixture(self):
        modules = [f"Course-Manual-Module-{n:02d}-Module-{n}.md" for n in range(1, 12)]
        appendices = [f"Appendix-{n}-Appendix-{n}.md" for n in range(1, 7)]
        for relative in [*modules, *appendices, "Syllabus.md", "submission-checklist.md"]:
            self.write(relative)
        content = "\n".join(
            [*(f"File: `{path}`" for path in modules),
             *(f"- **Appendix {n}** — Appendix {n} · `{path}`" for n, path in enumerate(appendices, 1))]
        ) + "\n"
        self.write("Content.md", content)
        for relative in checker.EXPECTED_WORKFLOW_PATHS:
            if not (self.root / relative).exists():
                self.write(relative)
        source_paths = [*modules, *appendices, "Syllabus.md", "submission-checklist.md"]
        workflow_paths = sorted(checker.EXPECTED_WORKFLOW_PATHS)
        source_hashes = {relative: checker.sha256(self.root / relative) for relative in source_paths}
        workflow_hashes = {relative: checker.sha256(self.root / relative) for relative in workflow_paths}
        manifest = {
            "schema": checker.MANIFEST_SCHEMA_V2,
            "exam_code": "CLI35",
            "module_count": 11,
            "appendix_count": 6,
            "has_introduction": False,
            "files": source_hashes,
            "bundle_sha256": checker.bundle_sha256(source_hashes),
            "workflow_files": workflow_hashes,
            "workflow_bundle_sha256": checker.bundle_sha256(workflow_hashes),
        }
        self.write("SOURCE-MANIFEST.json", json.dumps(manifest, indent=2, sort_keys=True) + "\n")

    def test_exact_package_passes(self):
        result = checker.check_package(self.root)
        self.assertEqual(result["status"], "PASS", result["failures"])

    def test_split_syllabus_and_external_page_tree_rejected(self):
        self.write("Syllabus-Module-01.md")
        self.write("figures/appendix-091.webp")
        self.assertEqual(checker.check_package(self.root)["status"],"FAIL")

    def test_solution_cannot_replace_a_reference_even_at_same_count(self):
        (self.root/"Appendix-6-Appendix-6.md").rename(self.root/"Appendix-7-Solutions.md")
        result=checker.check_package(self.root)
        self.assertIn("answer package must contain exactly Appendices 1–6", result["failures"])

    def test_changed_source_hash_fails(self):
        self.write("Course-Manual-Module-01-Module-1.md", "changed\n")
        result = checker.check_package(self.root)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("source hash changed" in item for item in result["failures"]))

    def test_wrong_course_count_fails_closed(self):
        manifest_path = self.root / "SOURCE-MANIFEST.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["module_count"] = 12
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        result = checker.check_package(self.root)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("CLI35 requires module_count=11" in item for item in result["failures"]))

    def test_path_traversal_in_manifest_is_rejected(self):
        manifest_path = self.root / "SOURCE-MANIFEST.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["files"]["../outside.md"] = "0" * 64
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        result = checker.check_package(self.root)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("source path is unsafe" in item for item in result["failures"]))

    def test_development_artifact_is_rejected_then_explicitly_allowed(self):
        self.write("tmp/page.webp", "temporary\n")
        result = checker.check_package(self.root)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("development artifacts" in item for item in result["failures"]))
        self.assertEqual(checker.check_package(self.root, allow_development_artifacts=True)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
