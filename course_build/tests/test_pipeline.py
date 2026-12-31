"""Safety barriers, PDF boundaries and course ownership."""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

import split_corpus
from course_build import sources, split
from course_build.catalog import MODULES, APPENDICES, NOTES
from course_build.sources import NAMES


class PipelineTests(unittest.TestCase):
    def test_no_default_or_unsafe_course(self):
        for argv in ([],["../"],["missing"]):
            with self.subTest(argv=argv), patch.object(sys, "argv", ["split_corpus.py",*argv]), \
                    redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                split_corpus.main()
            self.assertEqual(error.exception.code,2)

    def test_exclusive_and_symlink_destination(self):
        with tempfile.TemporaryDirectory() as base, patch.object(sources,"ROOT",Path(base)):
            root=Path(base)/"KnowledgeBase"
            root.mkdir()
            old=root/NAMES["CLI34"]
            old.mkdir()
            (old/"keep").write_text("untouched")
            (root/NAMES["CLI35"]).symlink_to(old,target_is_directory=True)
            for c in NAMES:
                with self.assertRaises(ValueError):
                    split.build(c,split_corpus.slug)
            self.assertEqual((old/"keep").read_text(),"untouched")

    def test_bad_source_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as base, patch.object(sources,"ROOT",Path(base)), \
                patch.object(split,"read_inputs",side_effect=ValueError("bad source")):
            root=Path(base)/"KnowledgeBase"
            root.mkdir()
            with self.assertRaisesRegex(ValueError,"bad source"):
                split.build("CLI35",split_corpus.slug)
            self.assertFalse(list(root.iterdir()))

    def test_missing_duplicate_and_reordered_pages_rejected(self):
        for case in ([1],[1,1],[2,1]):
            with self.assertRaises(ValueError):
                split.split_pages("".join(f"<!-- PDF page {n} -->\nx\n" for n in case),2)

    def test_real_corpora_preflight(self):
        for code in NAMES:
            inputs=split.read_inputs(code)
            files,images=split.compose(code,inputs,split_corpus.slug)
            self.assertEqual(sum(f.startswith("Course-Manual-Module-") for f in files),len(MODULES[code]))
            self.assertEqual(sum(f.startswith("Syllabus-Module-") for f in files),len(MODULES[code]))
            self.assertEqual(sum(f.startswith("Appendix-") for f in files),len(APPENDICES[code]))
            self.assertEqual("Course-Manual-Introduction.md" in files,code=="CLI34")
            for role,count in NOTES[code].items():
                self.assertEqual(sum(map(len,inputs[role][1].values())),count)
            for name in files:
                if name.startswith("Course-Manual-Module-"):
                    self.assertNotIn("All Modules: Answers",files[name])
            self.assertTrue(images)

    def test_legacy_destinations_are_protected(self):
        with tempfile.TemporaryDirectory() as base, patch.object(split_corpus,"ROOT",Path(base)):
            for name in split_corpus.EXAMS:
                folder=Path(base)/"KnowledgeBase"/name
                folder.mkdir(parents=True)
                (folder/"keep").write_text("existing corpus")
                with patch.object(sys,"argv",["split_corpus.py",name]), redirect_stderr(io.StringIO()), \
                        self.assertRaises(SystemExit):
                    split_corpus.main()
                self.assertEqual((folder/"keep").read_text(),"existing corpus")


if __name__=="__main__":
    unittest.main()
