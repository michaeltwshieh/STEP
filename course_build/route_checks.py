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
