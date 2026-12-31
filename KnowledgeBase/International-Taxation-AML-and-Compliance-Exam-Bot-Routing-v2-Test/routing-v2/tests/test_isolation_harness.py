import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "isolation_harness.py"
SPEC = importlib.util.spec_from_file_location("cli35_isolation_harness", SCRIPT)
assert SPEC and SPEC.loader
harness = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(harness)


class IsolationHarnessFailClosedTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.run_dir = Path(self.temporary.name) / "run"
        self.candidate = "candidateA"
        self.paths = harness.run_paths(self.run_dir, self.candidate)
        self.paths["manifest"].parent.mkdir(parents=True)
        self.paths["output"].mkdir(parents=True)
        harness.write_json(
            self.paths["manifest"],
            {"exam_code": harness.EXAM_CODE, "candidate_id": self.candidate, "files": []},
        )
        harness.write_json(
            self.paths["events"],
            {"candidate_id": self.candidate, "events": []},
        )

    def add_failure(self, reason="test_failure"):
        harness.append_event(
            self.paths,
            {
                "type": "hard_isolation_failure",
                "requested_path": "/forbidden",
                "permitted": False,
                "reason": reason,
            },
        )

    def test_run_answer_denial_fails_after_event_is_recorded(self):
        completed = subprocess.CompletedProcess(
            args=["answer"],
            returncode=0,
            stdout="caught permission error\n",
            stderr="",
        )
        denials = [{"operation": "file-read-data", "path": "/forbidden/answer"}]
        with mock.patch.object(harness, "sandbox_command", return_value=(completed, denials)):
            with self.assertRaisesRegex(harness.HarnessError, "sandbox denial"):
                harness.run_answer(self.run_dir, self.candidate, ["answer"], [])

        ledger = json.loads(self.paths["events"].read_text(encoding="utf-8"))
        self.assertEqual([event["sequence"] for event in ledger["events"]], [1, 2])
        self.assertEqual(ledger["events"][0]["type"], "answer_command")
        failure = ledger["events"][1]
        self.assertEqual(failure["type"], "hard_isolation_failure")
        self.assertEqual(failure["reason"], "sandbox_denial_during_answer")
        self.assertEqual(failure["denied_operations"], ["file-read-data"])
        self.assertTrue((self.paths["output"] / "answer.stdout").is_file())

    def test_lock_refuses_candidate_with_failure_ledger(self):
        self.add_failure()
        with self.assertRaisesRegex(harness.HarnessError, "cannot be locked"):
            harness.lock_answers(self.run_dir, [self.candidate])
        self.assertFalse((self.run_dir / "answer-lock.json").exists())

    def test_evaluator_refuses_failed_isolation_even_with_stale_lock(self):
        self.add_failure()
        harness.write_json(
            self.run_dir / "answer-lock.json",
            {
                "harness_version": harness.HARNESS_VERSION,
                "state": "LOCKED",
                "candidates": [],
            },
        )
        with self.assertRaisesRegex(harness.HarnessError, "failed isolation report"):
            harness.prepare_evaluator_inputs(self.run_dir, Path(self.temporary.name), [])
        self.assertFalse((self.run_dir / "evaluator-inputs").exists())

    def test_tax_appendix_7_solution_is_blocked(self):
        workspace = Path(self.temporary.name) / "workspace"
        workspace.mkdir()
        question = workspace / "question.md"
        workflow = workspace / "CLAUDE.md"
        question.write_text("question\n", encoding="utf-8")
        workflow.write_text("workflow\n", encoding="utf-8")
        for label in ("Appendix-7-Solutions-to-FATCA.md", "Appendix 07 Solutions.md", "appendix_7.md"):
            with self.subTest(name=label):
                appendix = workspace / label
                appendix.write_text("synthetic marker\n", encoding="utf-8")
                run_dir = Path(self.temporary.name) / "excluded-run"
                with self.assertRaisesRegex(harness.HarnessError, "forbidden answer material"):
                    harness.prepare_answer_inputs(run_dir, workspace, "candidateB", question, [workflow], [appendix])

    def test_tax_appendix_8_solution_is_blocked(self):
        workspace = Path(self.temporary.name) / "workspace-eight"
        workspace.mkdir()
        question = workspace / "question.md"
        workflow = workspace / "CLAUDE.md"
        appendix = workspace / "Appendix-8-Solutions-to-CRS.md"
        for path in (question, workflow, appendix):
            path.write_text("fixture\n", encoding="utf-8")
        run_dir = Path(self.temporary.name) / "eight-run"
        with self.assertRaisesRegex(harness.HarnessError, "forbidden answer material"):
            harness.prepare_answer_inputs(run_dir, workspace, "candidateD", question, [workflow], [appendix])

    def test_rejects_changed_course_file_before_staging(self):
        workspace = Path(self.temporary.name)
        question = workspace / "question.md"
        workflow = workspace / "Content.md"
        module = workspace / "Course-Manual-Module-01-Example.md"
        for path in (question, workflow, module):
            path.write_text("example", encoding="utf-8")
        harness.write_json(workspace / "SOURCE-MANIFEST.json", {
            "exam_code": harness.EXAM_CODE,
            "workflow_files": {workflow.name: harness.sha256(workflow)},
            "files": {module.name: harness.sha256(module)},
        })
        module.write_text("changed", encoding="utf-8")
        with mock.patch.object(harness, "ROOT", workspace):
            with self.assertRaisesRegex(harness.HarnessError, "unregistered or changed course"):
                harness.prepare_answer_inputs(workspace / "outside", workspace, self.candidate,
                                              question, [workflow], [module])
        self.assertFalse((workspace / "outside").exists())

    def stage_command(self, *, change_stdout=False):
        completed = subprocess.CompletedProcess(["answer"], 0, "example", "")
        with mock.patch.object(harness, "sandbox_command", return_value=(completed, [])):
            harness.run_answer(self.run_dir, self.candidate, ["answer"], [])
        if change_stdout:
            (self.paths["output"] / "answer.stdout").write_text("different", encoding="utf-8")
        for path in self.paths["output"].iterdir():
            harness.stage_output(self.run_dir, self.candidate, path)

    def test_changed_command_output_cannot_be_locked(self):
        self.stage_command(change_stdout=True)
        with self.assertRaisesRegex(harness.HarnessError, "staged stdout differs"):
            harness.lock_answers(self.run_dir, [self.candidate])
        self.assertFalse((self.run_dir / "answer-lock.json").exists())

    def test_missing_event_ledger_stops_release(self):
        self.stage_command()
        harness.lock_answers(self.run_dir, [self.candidate])
        self.paths["events"].unlink()
        self.assertEqual("FAIL", harness.isolation_report(self.run_dir)["status"])
        with self.assertRaisesRegex(harness.HarnessError, "failed isolation report"):
            harness.prepare_evaluator_inputs(self.run_dir, Path(self.temporary.name), [])
        self.assertFalse((self.run_dir / "evaluator-inputs").exists())

    def test_wrong_course_lock_stops_release(self):
        self.stage_command()
        harness.lock_answers(self.run_dir, [self.candidate])
        with mock.patch.object(harness, "EXAM_CODE", "OTHER"):
            with self.assertRaisesRegex(harness.HarnessError, "answer lock does not match"):
                harness.prepare_evaluator_inputs(self.run_dir, Path(self.temporary.name), [])
        self.assertFalse((self.run_dir / "evaluator-inputs").exists())

    def test_missing_run_does_not_pass_report(self):
        self.assertEqual("FAIL", harness.isolation_report(self.run_dir / "absent")["status"])

    def test_invalid_rubric_list_can_be_corrected_after_lock(self):
        self.stage_command()
        harness.lock_answers(self.run_dir, [self.candidate])
        root = Path(self.temporary.name)
        rubric = root / "rubric.md"
        rubric.write_text("synthetic rubric", encoding="utf-8")
        target = self.run_dir / "evaluator-inputs"
        for files in ([], [rubric, root / "missing.md"], [rubric, rubric]):
            with self.subTest(files=files), mock.patch.object(harness.shutil, "copyfile") as copy:
                with self.assertRaises(harness.HarnessError):
                    harness.prepare_evaluator_inputs(self.run_dir, root, files)
                copy.assert_not_called()
                self.assertFalse(target.exists())
        result = harness.prepare_evaluator_inputs(self.run_dir, root, [rubric])
        self.assertEqual(result["state"], "EVALUATOR_READY_AFTER_LOCK")
        self.assertEqual(json.loads((target / "manifest.json").read_text()), result)
        self.assertEqual((target / "evaluation" / rubric.name).read_bytes(), rubric.read_bytes())
        with self.assertRaisesRegex(harness.HarnessError, "already prepared"):
            harness.prepare_evaluator_inputs(self.run_dir, root, [rubric])

    def test_incomplete_evaluator_copy_is_never_published(self):
        self.stage_command()
        harness.lock_answers(self.run_dir, [self.candidate])
        root = Path(self.temporary.name)
        rubric = root / "rubric.md"
        rubric.write_text("synthetic rubric", encoding="utf-8")
        target = self.run_dir / "evaluator-inputs"
        copy = harness.shutil.copyfile

        def partial_copy(source, destination):
            self.assertFalse(target.exists())
            if source.name == rubric.name:
                destination.write_bytes(b"partial")
            else:
                copy(source, destination)

        with mock.patch.object(harness.shutil, "copyfile", side_effect=partial_copy):
            with self.assertRaisesRegex(harness.HarnessError, "changed while staging"):
                harness.prepare_evaluator_inputs(self.run_dir, root, [rubric])
        self.assertFalse(target.exists())
        self.assertFalse(list(self.run_dir.glob(".evaluator-*")))
        harness.prepare_evaluator_inputs(self.run_dir, root, [rubric])
        self.assertTrue((target / "manifest.json").is_file())

    def test_answer_key_name_is_blocked_from_answer_inputs(self):
        workspace = Path(self.temporary.name) / "workspace-key"
        workspace.mkdir()
        question = workspace / "question.md"
        workflow = workspace / "CLAUDE.md"
        answer_key = workspace / "Course-Manual-Self-Assessment-Answers.md"
        for path in (question, workflow, answer_key):
            path.write_text("fixture\n", encoding="utf-8")
        run_dir = Path(self.temporary.name) / "key-run"
        with self.assertRaisesRegex(harness.HarnessError, "forbidden answer material"):
            harness.prepare_answer_inputs(run_dir, workspace, "candidateC", question, [workflow], [answer_key])


if __name__ == "__main__":
    unittest.main()
