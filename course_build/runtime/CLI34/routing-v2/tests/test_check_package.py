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
        modules = [f"Course-Manual-Module-{n:02d}-Module-{n}.md" for n in range(1, 13)]
        appendices = [f"Appendix-{n}-Appendix-{n}.md" for n in range(1, 24)] + ["Appendix-22A-IPS.md"]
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
            "course": "STEP Advanced Certificate in Trustees' Duties - Investment and Management of the Trust Fund",
            "exam_code": "CLI34",
            "module_count": 12,
            "appendix_count": 24,
            "has_introduction": True,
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
        manifest["module_count"] = 11
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        result = checker.check_package(self.root)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("CLI34 requires module_count=12" in item for item in result["failures"]))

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
    def test_policy_execution_follows_the_selected_specimen_and_scope(self):
        fixture=fixtures.RoutePlanValidatorTests()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        subject, doc=fixture.example_document()
        plan, route=CourseRoutingTests.real_plan(self,"Produce the policy in the supplied format.",[
            ("Appendix-22A-*.md","For and on behalf of the Investment Manager","course_appendix",151)
        ])
        route["answer_unit"].update(mode="DRAFTING",command_word="prepare")
        route["requested_document_chain"]=subject["requested_document_chain"]
        route["entities"]=[dict(id="trustee",entity_type="unspecified",capacities=["trustee"],cardinalities=[]),
                           dict(id="manager",entity_type="investment_manager",capacities=["investment_manager"],cardinalities=[])]
        doc.update(kind="investment_policy_statement",scope="complete",actor_id="trustee",
                   target_instrument="Policy",route_ids=["route2"])
        route["claims"][0].update(kind="document_assertion",text="Policy execution.",route_ids=["route2"])
        plan.assert_invalid(route,"DOCUMENT_COUNT_RECONCILIATION")
        fixture.add_signature(route,doc,"trustee")
        plan.assert_invalid(route,"DOCUMENT_AUTHORITY")
        fixture.add_signature(route,doc,"manager")
        plan.assert_valid(route)
        doc.update(scope="extract",kind="clause",execution_required=False,execution_blocks=[])
        for field in ("expected_counts","actual_counts"):
            route["requested_document_chain"][field]["execution_blocks"]=0
        plan.assert_valid(route)

    def test_flat_runtime_and_layouts(self):
        self.assertFalse(list(ROOT.glob("*Self-Assessment-Answers*")))
        self.assertFalse(list(ROOT.glob("Syllabus-Module-*")))
        self.assertFalse((ROOT/"figures").exists())
        self.assertFalse((ROOT/"Course-Manual-Introduction.md").exists())
        for path in ROOT.glob("*.md"):
            body = path.read_text()
            self.assertNotRegex(body,r"\ufffe|\ufffd|\.\./|figures/|Syllabus-Module-|Course-Manual-Introduction\.md")
        self.assertIn("### PDF page 5\n",next(ROOT.glob("Course-Manual-Module-01-*")).read_text())
        self.assertIn("Total return",next(ROOT.glob("Course-Manual-Module-02-*")).read_text())
        self.assertIn("Ratio formulae",next(ROOT.glob("Appendix-17-*")).read_text())

    def test_conflicting_references_have_distinct_locations(self):
        route=CONTENT.split("### 2. ",1)[1].split("### 3. ",1)[0]
        for label in ("22","22A","23"):
            self.assertIn(f"Appendix {label}**",route)
        self.assertIn("bill of sale",CONTENT.lower())
        self.assertIn("THIS BILL OF SALE WITNESSES",next(ROOT.glob("Appendix-21-*.md")).read_text())
        self.assertIn("commercial paper",CONTENT.split("## Known source and index warnings")[1].split("## Appendix file registry")[0])


SOURCE_CLAIM = 'The questionnaire elicits attitudes to investment risk.'


def numeric_fixture():
    context="Opening value £200, closing value £180 and cash income £8."
    question="Which is the correct total return for the period?"
    options=["−10%", "−6%", "4%"]
    source=("Course-Manual-Module-02-*.md","1.1 Historic total return","course_manual",54)
    calc=dict(formula="100 × (income + close − open) / open",substitution="100 × (8 + 180 − 200) / 200",
              units="per cent",independent_check="200 × 0.94 = 188 = 180 + 8")
    return context,question,options,source,calc


if __name__ == "__main__":
    unittest.main()
