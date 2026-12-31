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
        self.assertIn("practice", (ROOT/"README.md").read_text())
        syllabus=(ROOT/"Syllabus.md").read_text()
        chunks=re.split(r"(?m)^## Module (\d+) — ",syllabus)
        self.assertEqual(list(map(int,chunks[1::2])),list(range(1,MANIFEST["module_count"]+1)))
        for i,section in enumerate(chunks[2::2],1):
            with self.subTest(module=i):
                module, = ROOT.glob(f"Course-Manual-Module-{i:02}-*.md")
                self.assertIn(f"File: `{module.name}`", CONTENT)
                self.assertIn(f"Syllabus: `Syllabus.md` · Module {i}", CONTENT)
                self.assertIn("purpose",section.lower())
                self.assertIn("by the end",section.lower())
                self.assertIn("Self-assessment questions · p.",CONTENT.split(f"### Module {i} — ",1)[1].split("\n### ",1)[0])
                self.assertIn("self-assessment questions",module.read_text().lower())
                self.assertNotIn("All Modules: Answers",module.read_text())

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
                self.assertEqual(re.search(r"\*\*Module (\d+)\*\*",block)[1],str(owner))
                self.assertIn(cue,block)
        for bad in WRONG_ROUTES:
            self.assertNotIn(bad,CONTENT)

    def test_every_appendix_route_and_page_span(self):
        routes=CONTENT.split("## Issue routes",1)[1].split("## Known source and index warnings",1)[0]
        for path in ROOT.glob("Appendix-*.md"):
            label=path.name.split("-")[1]
            with self.subTest(appendix=label):
                self.assertRegex(routes,rf"\bAppendix {label}\b")
                markers=re.findall(r"(?m)^### PDF page (\d+)$",path.read_text())
                span="p. "+markers[0] if len(markers)==1 else f"pp. {markers[0]}–{markers[-1]}"
                self.assertIn(f"`{path.name}` · Appendix PDF {span}",CONTENT)

    def test_every_indexed_heading_on_its_named_page(self):
        outline=CONTENT.split("## Module file index and section outlines",1)[1]
        for block in outline.split("\n### ")[1:]:
            path=re.search(r"`(Course-Manual-Module-[^`]+\.md)`",block)[1]
            raw=(ROOT/path).read_text()
            entries=re.findall(r"(?m)^- (.+) · p\. (\d+)$",block)
            self.assertTrue(entries,path)
            for heading,number in entries:
                with self.subTest(file=path,heading=heading,page=number):
                    self.assertTrue(fixtures.VALIDATOR.course_pinpoint_matches(
                        raw, dict(pinpoint=heading,pdf_page=int(number))))

    def test_every_transcription_is_locatable_by_its_heading(self):
        for path in [*ROOT.glob("Course-Manual-*.md"),*ROOT.glob("Appendix-*.md")]:
            raw=path.read_text()
            _,found,layouts=raw.partition("## Verified layout transcription")
            if not found:
                continue
            headings=re.findall(r"(?m)^### (.+)$",layouts)
            self.assertTrue(headings,path.name)
            for heading in headings:
                with self.subTest(path=path.name,heading=heading):
                    start=int(re.search(r"PDF pp?\. (\d+)",heading)[1])
                    self.assertTrue(fixtures.VALIDATOR.course_pinpoint_matches(
                        raw,dict(pinpoint=heading,pdf_page=start)))
                    self.assertFalse(fixtures.VALIDATOR.course_pinpoint_matches(
                        raw,dict(pinpoint=heading,pdf_page=1)))

    def real_plan(self,question,sources):
        fixture = fixtures.RoutePlanValidatorTests()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        fixture.question_path.write_text(question)
        plan = fixture.base_plan()
        # Do not inherit a fictitious forum, parties or marks from the schema fixture.
        for key in fixtures.VALIDATOR.CLASSIFICATION_FIELDS:
            plan.pop(key,None)
        plan["entities"]=[]
        plan["facts"][0].update(subject_id=None,value=question,text=question)
        root = fixture.source_root
        (root/"SOURCE-MANIFEST.json").write_bytes((ROOT/"SOURCE-MANIFEST.json").read_bytes())
        plan["answer_unit"].update(requested_deliverables=[question],marks=None,
                                   command_word=question.split()[0].lower())
        access=plan["source_access"]
        for i,(pattern,pinpoint,namespace,page) in enumerate(sources,2):
            src, = ROOT.glob(pattern)
            self.assertIn(pinpoint.lower(),src.read_text().lower())
            (root/src.name).write_bytes(src.read_bytes())
            plan["namespaces"][namespace].append(src.name)
            item = dict(path=src.name,namespace=namespace,role="incorporated")
            access["allowlist"].append(item)
            access["actual_open"].append(dict(item,sha256=hashlib.sha256(src.read_bytes()).hexdigest()))
            route = dict(plan["routes"][0],id=f"route{i}",unique_contribution=pinpoint,
                         source=dict(namespace=namespace,path=src.name,pinpoint=pinpoint,pdf_page=page))
            plan["routes"].append(route)
            plan["final_trace"].append(dict(plan["final_trace"][0],id=f"trace{i}",
                                           route_id=route["id"],contribution=pinpoint))
        access["allowlist_sha256"]=fixtures.allowlist_hash(access["allowlist"])
        return fixture,plan

    def test_real_source_plan_and_tamper_rejection(self):
        fixture,plan=self.real_plan(TASK,SOURCES)
        claim=SOURCE_CLAIM
        plan["claims"][0].update(text=claim,route_ids=["route2","route3"])
        report,code=fixture.validate(plan)
        self.assertEqual(code,0,report)
        source=plan["routes"][-1]["source"]
        page=source["pdf_page"]
        source["pdf_page"]=1
        report,code=fixture.validate(plan)
        self.assertEqual(code,1,report)
        self.assertIn("SOURCE_PINPOINT",fixture.failed_codes(report))
        source["pdf_page"]=page
        (fixture.source_root/source["path"]).write_bytes(b"altered fixture")
        report,code=fixture.validate(plan)
        self.assertEqual(code,1)
        self.assertIn("SOURCE_FILE_INTEGRITY",fixture.failed_codes(report))

    def test_numeric_mcq_with_real_source_and_three_options(self):
        context,question,options,source,calc=numeric_fixture()
        stem=context+" "+question+" "+" ".join(f"{k}. {v}" for k,v in zip("ABC",options))
        fixture,plan=self.real_plan(stem,[source])
        plan["answer_unit"].update(mode="MCQ",polarity="correct",command_word="select",
                                   mcq_options=list("ABC"),closest_options=["A","B"],
                                   selected_option="B",calculation_required=True)
        plan["claims"]=[dict(id=kind+label,kind=kind,option=label,text=value,route_ids=["route2"],
                             disposition="supported" if label=="B" else "refuted")
                        for label,value in zip("ABC",options)
                        for kind in ("mcq_subclaim","mcq_option_conclusion")]
        plan["calculations"]=[dict(calc,id="work",inputs=context,result=options[1],
                                   route_ids=["route1","route2"],rounding="exact")]
        fixture.assert_valid(plan)
        plan["answer_unit"]["selected_option"]="A"
        fixture.assert_invalid(plan,"FACT_CLAIM_DISPOSITIONS")
        plan["answer_unit"]["selected_option"]="B"
        plan["calculations"]=[]
        fixture.assert_invalid(plan,"CALCULATION_EVIDENCE")

TASK = 'Distinguish beneficiary disclosure from the preparation of trust accounts.'
SOURCES = [('Course-Manual-Module-10-*.md', 'Disclosure of trust-related information', 'course_manual', 274), ('Appendix-5-*.md', 'The purpose and use of trust accounts', 'course_appendix', 75)]
SCENARIOS = [(1, 1, 'Appendix 2'), (2, 2, 'proliferation'), (3, 2, 'dishonesty'), (4, 3, 'Appendix 6'), (5, 4, 'Module 5'), (6, 5, 'Module 6'), (7, 6, 'Appendix 1'), (8, 7, 'likelihood'), (9, 8, 'STEP'), (10, 9, 'Appendix 3'), (11, 10, 'Appendix 5'), (12, 11, 'FATF')]
WRONG_ROUTES = ['Module 9** for FATCA', 'Module 8** for entity-specific taxation', 'Module 12,']
MANUAL_NOTES = 282
APPENDIX_NOTES = 17

if __name__ == "__main__":
    unittest.main()
