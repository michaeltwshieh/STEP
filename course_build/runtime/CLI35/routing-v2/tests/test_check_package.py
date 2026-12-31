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
            [*(f"### Module {n} — Fixture\n\nFile: `{path}`" for n,path in enumerate(modules,1)),
             *(f"- **Appendix {path.split('-')[1]}** — Fixture · `{path}`" for path in appendices)]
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
            "course": 'STEP Advanced Certificate in Principles of International Taxation, AML and Compliance (International)',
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

    def test_mislabelled_sources_fail_even_with_updated_hashes(self):
        path = self.root / "Content.md"
        wrong = path.read_text().replace("### Module 1 —", "### Module 2 —")
        path.write_text(wrong.replace("**Appendix 1**", "**Appendix 2**"))
        manifest_path = self.root / "SOURCE-MANIFEST.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["workflow_files"]["Content.md"] = checker.sha256(path)
        manifest["workflow_bundle_sha256"] = checker.bundle_sha256(manifest["workflow_files"])
        manifest["course"] = "Wrong course"
        manifest_path.write_text(json.dumps(manifest))
        result = checker.check_package(self.root)
        for issue in ["Module 2", "Appendix 2", "course identity"]:
            self.assertTrue(any(issue in failure for failure in result["failures"]),result)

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


class SubjectChecks(unittest.TestCase):
    def test_reporting_work_does_not_require_an_unrelated_approval(self):
        fixture=fixtures.RoutePlanValidatorTests()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        plan, doc=fixture.example_document()
        plan["entities"][0].update(entity_type="company",capacities=["service_provider","corporate_director"])
        for kind in ("risk_register","risk_plan","checklist","self_certification","tax_report"):
            with self.subTest(kind=kind):
                doc["kind"]=kind
                fixture.assert_valid(plan)

    def test_tax_reporting_and_account_holder_counts(self):
        fixture=fixtures.RoutePlanValidatorTests()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        plan=fixture.sourced_plan()
        entity=plan["entities"][0]
        entity.update(entity_type="trust",capacities=["trust","non_reporting_financial_institution"])
        for kind,number in (("accounts",2),("controlling_persons",3)):
            plan["facts"].append(dict(plan["facts"][0],id=kind,kind="cardinality",value=number))
            entity["cardinalities"].append(dict(kind=kind,count=number,fact_ids=[kind]))
        fixture.assert_valid(plan)

    def test_flat_runtime_and_layouts(self):
        self.assertFalse(list(ROOT.glob("*Self-Assessment-Answers*")))
        self.assertFalse(list(ROOT.glob("Syllabus-Module-*")))
        self.assertFalse((ROOT/"figures").exists())
        self.assertFalse((ROOT/"Course-Manual-Introduction.md").exists())
        for path in ROOT.glob("*.md"):
            body = path.read_text()
            self.assertNotRegex(body,r"\ufffe|\ufffd|\.\./|figures/|Syllabus-Module-|Course-Manual-Introduction\.md")
        self.assertEqual({p.name.split("-")[1] for p in ROOT.glob("Appendix-*.md")},set("123456"))
        self.assertIn("460,200",next(ROOT.glob("Appendix-5-*")).read_text())
        self.assertNotIn("Appendix-7-", CONTENT)
        self.assertNotIn("Appendix-8-", CONTENT)

    def test_conflicting_references_have_distinct_locations(self):
        for n,page in enumerate((174,175,175,176,187,188,188,189),1):
            self.assertIn(f"- Task 6.{n} · p. {page}",CONTENT)
        for section in ("1.6.1","1.6.2","1.6.3","2.4.7.1","2.4.7.2","2.4.7.3","10.1.1"):
            self.assertIn(f"- {section} ",CONTENT)
        self.assertIn("examinable syllabus",CONTENT)


SOURCE_CLAIM = 'An accounting record serves a different purpose from a decision on disclosure.'


def numeric_fixture():
    context="The buyer pays $360 including tax. The supplier keeps $300. Sales are 800 units."
    question="Which is the correct total amount collected as tax?"
    options=["$60", "$48,000", "$288,000"]
    source=("Course-Manual-Module-04-*.md","paid to the tax authorities","course_manual",87)
    calc=dict(formula="(gross price − net price) × quantity",substitution="(360 − 300) × 800",
              units="dollars",independent_check="288,000 − 240,000 = 48,000")
    return context,question,options,source,calc


if __name__ == "__main__":
    unittest.main()
