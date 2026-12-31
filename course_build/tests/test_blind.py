"""Exercise the real CLI35 package and macOS child boundary with disposable inputs."""
import sys
import tempfile
import unittest
from pathlib import Path

from course_build import blind
from course_build.package import assemble,put
from course_build.sources import ROOT,NAMES


class BlindTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir=Path(temp.name)
        self.bot=self.dir/"package"
        put(self.bot,assemble("CLI35"))
        self.h=blind.load(self.bot)
        self.corpus=ROOT/"KnowledgeBase"/NAMES["CLI35"]
        self.run=self.dir/"run"
        self.q=self.dir/"question.txt"
        self.q.write_text("Synthetic isolation check")
        self.names=[next(self.bot.glob("Course-Manual-Module-06-*.md")).name]

    def test_no_solution_copies_and_no_renamed_inputs(self):
        for label in ("7","8"):
            original,=self.corpus.glob(f"Appendix-{label}-*.md")
            self.assertFalse((self.bot/original.name).exists())
            raw=original.read_bytes()
            self.assertTrue(all(raw not in p.read_bytes() for p in self.bot.rglob("*") if p.is_file()))
            self.q.write_bytes(raw)
            with self.assertRaisesRegex(self.h.HarnessError,"forbidden"):
                self.h.prepare_answer_inputs(self.dir/label,self.dir,"solo",self.q,
                    [self.bot/"Content.md"],[self.bot/self.names[0]])

    @unittest.skipUnless(sys.platform=="darwin","Requires macOS Seatbelt")
    def test_real_sandbox_and_lock(self):
        h=self.h
        with self.assertRaisesRegex(h.HarnessError,"before answer hash lock"):
            h.prepare_evaluator_inputs(self.run,self.corpus,[])
        blind.answer(self.bot,self.run,self.q,self.names,["/bin/cat","question/question.txt"])
        self.assertEqual((self.run/"answer-outputs/solo/answer.stdout").read_text(),self.q.read_text())
        self.assertEqual(h.isolation_report(self.run)["status"],"PASS")
        blind.evaluate(self.bot,self.run,self.corpus,"7")
        f,=(self.run/"evaluator-inputs/evaluation").glob("Appendix-7-*.md")
        self.assertEqual(f.read_bytes(),(self.corpus/f.name).read_bytes())
        self.assertFalse(list((self.run/"opened-inputs").rglob("Appendix-7-*")))

    @unittest.skipUnless(sys.platform=="darwin","Requires macOS Seatbelt")
    def test_sandbox_blocks_external_sentinel(self):
        sentinel=self.dir/"excluded.txt"
        sentinel.write_text("synthetic evaluator-only sentinel")
        with self.assertRaisesRegex(RuntimeError,"sandbox denial|answer command failed"):
            blind.answer(self.bot,self.run,self.q,self.names,["/bin/cat",str(sentinel)])
        output=self.run/"answer-outputs/solo"
        self.assertEqual((output/"answer.stdout").read_bytes(),b"")
        self.assertIn("Operation not permitted",(output/"answer.stderr").read_text())
        self.assertEqual(self.h.isolation_report(self.run)["status"],"FAIL")
        self.assertFalse((self.run/"answer-lock.json").exists())
