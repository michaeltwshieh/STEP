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


"""Package-level source and routing regressions, run with unittest discovery."""
import hashlib
import json
import re
import unittest
from pathlib import Path

import test_validate_route_plan as fixtures

ROOT = Path(__file__).resolve().parents[2]
CONTENT = (ROOT/"Content.md").read_text(encoding="utf-8")
MANIFEST = json.loads((ROOT/"SOURCE-MANIFEST.json").read_text(encoding="utf-8"))
CODE = fixtures.VALIDATOR.EXAM_CODE


class CourseRoutingTests(unittest.TestCase):
    def test_course_ownership_and_syllabus(self):
        self.assertEqual(CODE, MANIFEST["exam_code"])
        self.assertIn(CODE, (ROOT/"CLAUDE.md").read_text())
        self.assertIn("NO-GO", (ROOT/"README.md").read_text())
        for i in range(1,MANIFEST["module_count"]+1):
            with self.subTest(module=i):
                module, = ROOT.glob(f"Course-Manual-Module-{i:02}-*.md")
                syllabus = ROOT/"Syllabus.md"
                self.assertIn(f"File: `{module.name}`", CONTENT)
                self.assertIn(f"Syllabus: `Syllabus.md` · Module {i}", CONTENT)
                self.assertIn(f"## Module {i} —", syllabus.read_text())
                self.assertIn("by the end", syllabus.read_text().lower())
                self.assertIn("self-assessment questions",module.read_text().lower())
                self.assertNotIn("All Modules: Answers",module.read_text())

    def test_flat_runtime_and_layouts(self):
        self.assertFalse(list(ROOT.glob("*Self-Assessment-Answers*")))
        self.assertFalse(list(ROOT.glob("Syllabus-Module-*")))
        self.assertFalse((ROOT/"figures").exists())
        self.assertFalse((ROOT/"Course-Manual-Introduction.md").exists())
        for path in ROOT.glob("*.md"):
            body = path.read_text()
            self.assertNotRegex(body,r"\ufffe|\ufffd|\.\./|figures/|Syllabus-Module-|Course-Manual-Introduction\.md")
        if CODE=="CLI34":
            self.assertIn("### PDF page 5\n",next(ROOT.glob("Course-Manual-Module-01-*")).read_text())
            self.assertIn("Total return",next(ROOT.glob("Course-Manual-Module-02-*")).read_text())
            self.assertIn("Ratio formulae",next(ROOT.glob("Appendix-17-*")).read_text())
        else:
            self.assertEqual({p.name.split("-")[1] for p in ROOT.glob("Appendix-*.md")},set("123456"))
            self.assertIn("460,200",next(ROOT.glob("Appendix-5-*")).read_text())
            self.assertNotIn("Appendix-7-", CONTENT)
            self.assertNotIn("Appendix-8-", CONTENT)

    def test_course_notes_are_contiguous(self):
        for prefix, expected in (("Course-Manual-",MANUAL_NOTES),("Appendix-",APPENDIX_NOTES)):
            numbers = []
            for path in ROOT.glob(prefix+"*.md"):
                main,_,notes=path.read_text().partition("\n## Footnotes\n")
                for n in re.findall(r"(?m)^(\d+)\. .+?  \*\(PDF p\. \d+\)\*$",notes):
                    self.assertIn("["+n+"]",main)
                    numbers.append(int(n))
            self.assertEqual(sorted(numbers),list(range(1,expected+1)))

    def test_issue_routes_and_exclusions(self):
        for section, owner, cue in SCENARIOS:
            with self.subTest(section=section):
                block=CONTENT.split(f"### {section}. ",1)[1].split("\n### ",1)[0]
                self.assertIn(f"**Module {owner}",block.split("\n- Add",1)[0])
                self.assertIn(cue,block)
        for bad in WRONG_ROUTES:
            self.assertNotIn(bad,CONTENT)

    def test_real_source_plan_and_tamper_rejection(self):
        fixture = fixtures.RoutePlanValidatorTests()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        plan = fixture.base_plan()
        root = fixture.source_root
        (root/"SOURCE-MANIFEST.json").write_bytes((ROOT/"SOURCE-MANIFEST.json").read_bytes())
        plan["answer_unit"]["requested_deliverables"] = [TASK]
        access=plan["source_access"]
        for i,(pattern,pinpoint,namespace) in enumerate(SOURCES,2):
            src, = ROOT.glob(pattern)
            self.assertIn(pinpoint.lower(),src.read_text().lower())
            (root/src.name).write_bytes(src.read_bytes())
            plan["namespaces"][namespace].append(src.name)
            item = dict(path=src.name,namespace=namespace,role="incorporated")
            access["allowlist"].append(item)
            access["actual_open"].append(dict(item,sha256=hashlib.sha256(src.read_bytes()).hexdigest()))
            route = dict(plan["routes"][0],id=f"route{i}",unique_contribution=pinpoint,
                         source=dict(namespace=namespace,path=src.name,pinpoint=pinpoint))
            plan["routes"].append(route)
            plan["final_trace"].append(dict(plan["final_trace"][0],id=f"trace{i}",
                                           route_id=route["id"],contribution=pinpoint))
        access["allowlist_sha256"]=fixtures.allowlist_hash(access["allowlist"])
        report,code=fixture.validate(plan)
        self.assertEqual(code,0,report)
        (root/src.name).write_bytes(b"altered fixture")
        report,code=fixture.validate(plan)
        self.assertEqual(code,1)
        self.assertIn("SOURCE_FILE_INTEGRITY",fixture.failed_codes(report))

TASK = 'Distinguish beneficiary disclosure from the preparation of trust accounts.'
SOURCES = [('Course-Manual-Module-10-*.md', 'Disclosure of trust-related information', 'course_manual'), ('Appendix-5-*.md', 'Trust accounts', 'course_appendix')]
SCENARIOS = [(1, 1, 'Appendix 2'), (4, 3, 'Appendix 6'), (5, 4, 'Module 5'), (6, 5, 'Module 6'), (7, 6, 'Appendix 1'), (10, 9, 'Appendix 3'), (11, 10, 'Appendix 5'), (12, 11, 'FATF')]
WRONG_ROUTES = ['Module 9** for FATCA', 'Module 8** for entity-specific taxation', 'Module 12,']
MANUAL_NOTES = 282
APPENDIX_NOTES = 17

if __name__ == "__main__":
    unittest.main()
