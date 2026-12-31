import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "isolation_harness.py"
SPEC = importlib.util.spec_from_file_location("trust_isolation_harness", SCRIPT)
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
            {"candidate_id": self.candidate, "files": []},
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
        appendix = workspace / "Appendix-7-Solutions-to-FATCA.md"
        question.write_text("question\n", encoding="utf-8")
        workflow.write_text("workflow\n", encoding="utf-8")
        appendix.write_text("instructional appendix\n", encoding="utf-8")
        run_dir = Path(self.temporary.name) / "allowed-run"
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
