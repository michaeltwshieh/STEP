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
