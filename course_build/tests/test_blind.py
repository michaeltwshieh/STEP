"""Exercise the answer-only distributions. All questions and evaluator files are synthetic."""
import io
import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from course_build import blind
from course_build.catalog import BOTS
from course_build.sources import NAMES, ROOT


class BlindTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.bot = ROOT / "KnowledgeBase" / BOTS["CLI35"]
        self.h = blind.load(self.bot)
        self.corpus = self.dir / "synthetic-evaluator"
        self.corpus.mkdir()
        self.run = self.dir / "run"
        self.q = self.dir / "question.txt"
        self.q.write_text("Synthetic isolation check", encoding="utf-8")
        self.names = [next(self.bot.glob("Course-Manual-Module-06-*.md")).name]

    def test_no_known_solution_copies_and_no_renamed_inputs(self):
        self.assertFalse(list(self.bot.glob("Appendix-[78]-*.md")))
        manifest = json.loads((self.bot / "SOURCE-MANIFEST.json").read_text())
        self.assertFalse(self.h.FORBIDDEN_SOURCE_HASHES.intersection(manifest["files"].values()))
        with mock.patch.object(self.h, "FORBIDDEN_SOURCE_HASHES", {self.h.sha256(self.q)}):
            with self.assertRaisesRegex(self.h.HarnessError, "forbidden"):
                self.h.prepare_answer_inputs(self.run, self.dir, "solo", self.q,
                                             [self.bot / "Content.md"], [self.bot / self.names[0]])

    def test_unregistered_or_duplicate_source_not_staged(self):
        for names in (["../elsewhere.md"], ["submission-checklist.md"], ["CLAUDE.md"], self.names * 2):
            with self.subTest(names=names), mock.patch.object(blind.sys, "platform", "darwin"):
                with self.assertRaisesRegex(ValueError, "distinct registered"):
                    blind.answer(self.bot, self.run, self.q, names, ["/bin/cat"])
                self.assertFalse(self.run.exists())

    def test_requested_course_must_match_registry_and_harness_before_staging(self):
        argv = ["blind", "answer", "--course", "CLI34", "--run", str(self.run),
                "--question", str(self.q), "--source", "Syllabus.md", "--", "/bin/cat"]
        with mock.patch.dict(blind.BOTS, {"CLI34": BOTS["CLI35"]}), mock.patch.object(sys, "argv", argv), \
                mock.patch.object(sys, "stderr", new_callable=io.StringIO) as error:
            with self.assertRaises(SystemExit):
                blind.main()
            self.assertIn("Selected course CLI34 does not match", error.getvalue())
        with mock.patch.object(blind, "load", return_value=self.h), mock.patch.object(self.h, "EXAM_CODE", "CLI34"):
            for code in ("CLI34", "CLI35"):
                with self.subTest(course=code), self.assertRaisesRegex(ValueError, "does not match"):
                    blind.answer(self.bot, self.run, self.q, ["Syllabus.md"], ["/bin/cat"], course=code)
        self.assertFalse(self.run.exists())

    def test_evaluator_needs_lock_and_separate_file(self):
        with self.assertRaisesRegex(ValueError, "before answer hash lock"):
            blind.evaluate(self.bot, self.run, self.corpus, "7")
        self.run.mkdir()
        (self.run / "answer-lock.json").write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Use --marking-dir"):
            blind.evaluate(self.bot, self.run, self.corpus, "8")
        with self.assertRaisesRegex(ValueError, "Use --marking-dir"):
            blind.evaluate(self.bot, self.run, None, files=["rubric.md"])
        with self.assertRaisesRegex(ValueError, "basenames"):
            blind.evaluate(self.bot, self.run, self.corpus, files=["../outside.md"])
        self.assertFalse((self.run / "evaluator-inputs").exists())

    def test_explicit_rubrics_and_legacy_archive_select_the_intended_files(self):
        self.run.mkdir()
        (self.run / "answer-lock.json").write_text("{}", encoding="utf-8")
        for code, name in BOTS.items():
            h = blind.load(ROOT / "KnowledgeBase" / name)
            argv = ["blind", "evaluate", "--course", code, "--run", str(self.run),
                    "--marking-dir", str(self.corpus), "--evaluation-file", "rubric.md",
                    "--evaluation-file", "marks.txt"]
            with self.subTest(course=code), mock.patch.object(sys, "argv", argv), \
                    mock.patch.object(blind, "load", return_value=h), \
                    mock.patch.object(h, "prepare_evaluator_inputs", return_value={"state": "READY"}) as prepare:
                blind.main()
                prepare.assert_called_once_with(self.run, self.corpus,
                                                [self.corpus / "rubric.md", self.corpus / "marks.txt"])

        archive = self.dir / "KnowledgeBase" / NAMES["CLI35"]
        archive.mkdir(parents=True)
        marker = archive / "Appendix-8-Solutions-Synthetic.md"
        marker.write_text("synthetic", encoding="utf-8")
        with mock.patch.object(blind, "ROOT", self.dir), mock.patch.object(blind, "load", return_value=self.h), \
                mock.patch.object(self.h, "prepare_evaluator_inputs", return_value={"state": "READY"}) as prepare:
            blind.evaluate(self.bot, self.run, None, "8")
            prepare.assert_called_once_with(self.run, archive, [marker])

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS Seatbelt")
    def test_real_sandbox_and_lock(self):
        h = self.h
        with self.assertRaisesRegex(h.HarnessError, "before answer hash lock"):
            h.prepare_evaluator_inputs(self.run, self.corpus, [])
        blind.answer(self.bot, self.run, self.q, self.names, ["/bin/cat", "question/question.txt"])
        self.assertEqual((self.run / "answer-outputs/solo/answer.stdout").read_text(), self.q.read_text())
        self.assertEqual(h.isolation_report(self.run)["status"], "PASS")
        original = self.corpus / "Appendix-7-Solutions-Synthetic.md"
        original.write_text("synthetic post-lock marker", encoding="utf-8")
        with mock.patch.object(sys, "argv", ["blind", "evaluate", "--run", str(self.run),
                                             "--marking-dir", str(self.corpus), "--appendix", "7"]):
            blind.main()
        copy = self.run / "evaluator-inputs/evaluation" / original.name
        self.assertEqual(copy.read_bytes(), original.read_bytes())
        self.assertFalse(list((self.run / "opened-inputs").rglob("Appendix-7-*")))

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS Seatbelt")
    def test_validator_and_flat_sources_are_available_inside_both_sandboxes(self):
        # An intentionally empty plan must yield a structural rejection, not a
        # missing-schema/file exception or an unavailable runtime.
        program = """
import json, pathlib, runpy
root = pathlib.Path("course")
assert pathlib.Path("workflow/README.md").is_file()
assert pathlib.Path("workflow/submission-checklist.md").is_file()
assert not (root / "submission-checklist.md").exists()
question = pathlib.Path("question/question.txt")
assert question.read_bytes() == (root / question).read_bytes()
manifest = json.loads((root / "SOURCE-MANIFEST.json").read_text())
validator = runpy.run_path("workflow/routing-v2/scripts/validate_route_plan.py")
schema = json.loads(validator["DEFAULT_SCHEMA"].read_text())
assert manifest["exam_code"] == validator["EXAM_CODE"]
report, status = validator["validate"]({}, schema, root)
assert status == 1 and report["status"] == "INVALID"
print(validator["EXAM_CODE"])
"""
        for code in ("CLI34", "CLI35"):
            with self.subTest(course=code):
                bot = ROOT / "KnowledgeBase" / BOTS[code]
                name = next(bot.glob("Appendix-7-*.md" if code == "CLI34" else "Course-Manual-Module-06-*.md")).name
                run = self.dir / code
                blind.answer(bot, run, self.q, [name], [str(self.h.SANDBOX_PYTHON), "-I", "-B", "-c", program])
                self.assertEqual((run / "answer-outputs/solo/answer.stdout").read_text().strip(), code)
                self.assertEqual((run / "opened-inputs/solo/course" / name).read_bytes(), (bot / name).read_bytes())
                self.assertEqual(json.loads((run / "answer-lock.json").read_text())["exam_code"], code)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS Seatbelt")
    def test_current_plan_can_validate_and_reach_a_separate_marker(self):
        # Submit only synthetic test metadata to the child. Its course evidence
        # must come from the staged file. No model or real marking key is used.
        program = """
import hashlib, json, os, pathlib, subprocess, sys
plan = json.loads(sys.argv[1])
out = pathlib.Path(os.environ["ROUTING_OUTPUT_ROOT"])
root = pathlib.Path(os.environ["ROUTING_INPUT_ROOT"]) / "course"
entries = plan["source_access"]["allowlist"]
sha = lambda data: hashlib.sha256(data).hexdigest()
plan["source_access"]["allowlist_sha256"] = sha(json.dumps(entries,sort_keys=True,separators=(",",":")).encode())
plan["source_access"]["actual_open"] = [dict(r,sha256=sha((root/r["path"]).read_bytes())) for r in entries]
(out/"plan.json").write_text(json.dumps(plan))
subprocess.run([sys.executable,"-I","-B","workflow/routing-v2/scripts/validate_route_plan.py",
                str(out/"plan.json"),"--source-root",str(root),"--output",str(out/"report.json")],
               check=True,stdout=subprocess.DEVNULL)
report = json.loads((out/"report.json").read_text())
assert report["status"] == "VALID" and report["render_authorization"]["decision"] == "render"
print("Synthetic check complete")
"""
        for code, folder in BOTS.items():
            with self.subTest(course=code):
                bot = ROOT / "KnowledgeBase" / folder
                fixtures = runpy.run_path(str(bot/"routing-v2/tests/test_validate_route_plan.py"))
                fixture = fixtures["RoutePlanValidatorTests"]()
                fixture.setUp()
                self.addCleanup(fixture.tearDown)
                plan = fixture.base_plan()
                for field in fixtures["VALIDATOR"].CLASSIFICATION_FIELDS:
                    plan.pop(field, None)
                plan.pop("requested_document_chain")
                plan["entities"] = []
                plan["facts"][0].update(subject_id=None, value="Review", text="Identify the passage.")
                question = "question/question.txt"
                plan["namespaces"]["exam_question"] = [question]
                plan["routes"][0]["source"]["path"] = question
                plan["source_access"]["allowlist"][0]["path"] = question
                number, page, heading = ((2,54,"1.1 Historic total return") if code=="CLI34" else
                                         (6,187,"3.4.8 How to report"))
                source, = bot.glob(f"Course-Manual-Module-{number:02}-*.md")
                plan["namespaces"]["course_manual"].append(source.name)
                plan["source_access"]["allowlist"].append(
                    dict(path=source.name,namespace="course_manual",role="incorporated"))
                plan["routes"].append(dict(plan["routes"][0],id="passage",unique_contribution=heading,
                    source=dict(namespace="course_manual",path=source.name,pdf_page=page,pinpoint=heading)))
                plan["claims"][0].update(route_ids=["passage"],text=heading)
                plan["final_trace"].append(dict(plan["final_trace"][0],id="location",
                                               route_id="passage",contribution=heading))
                run = self.dir / code
                blind.answer(bot,run,self.q,[source.name],
                             [str(self.h.SANDBOX_PYTHON),"-I","-B","-c",program,json.dumps(plan)],course=code)
                staged = run/"answer-outputs"/"solo"
                self.assertEqual(json.loads((staged/"report.json").read_text())["status"],"VALID")
                rubric = self.corpus/"rubric.md"
                rubric.write_text("Synthetic marker",encoding="utf-8")
                blind.evaluate(bot,run,self.corpus,files=[rubric.name],course=code)
                released=run/"evaluator-inputs"
                for name in ("plan.json","report.json","answer.stdout"):
                    self.assertEqual((released/"answers"/"solo"/name).read_bytes(),(staged/name).read_bytes())
                self.assertEqual((released/"evaluation"/rubric.name).read_bytes(),rubric.read_bytes())

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS Seatbelt")
    def test_sandbox_blocks_external_sentinel(self):
        sentinel = self.dir / "excluded.txt"
        sentinel.write_text("synthetic evaluator-only sentinel", encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "sandbox denial|answer command failed"):
            blind.answer(self.bot, self.run, self.q, self.names, ["/bin/cat", str(sentinel)])
        output = self.run / "answer-outputs/solo"
        self.assertEqual((output / "answer.stdout").read_bytes(), b"")
        self.assertIn("Operation not permitted", (output / "answer.stderr").read_text())
        self.assertEqual(self.h.isolation_report(self.run)["status"], "FAIL")
        self.assertFalse((self.run / "answer-lock.json").exists())
