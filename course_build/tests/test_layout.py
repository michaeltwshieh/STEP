"""Check the delivered folders, independently of the package generator."""
import json
import re
import unittest

from course_build.catalog import BOTS, ANSWERS
from course_build.sources import ROOT,NAMES,CORE
from course_build.split import read_inputs


class LayoutTests(unittest.TestCase):
    def test_runtime_tree_and_references(self):
        trust=ROOT/"KnowledgeBase"/"Trust-Exam-Bot-Routing-v2-Test"
        company=ROOT/"KnowledgeBase"/"Company-Law-Exam-Bot-Routing-v2-Test"
        def shape(folder):
            paths=set()
            for p in folder.rglob("*"):
                k=p.relative_to(folder).as_posix()
                if k.split("/")[0] in ("drafts","output","tmp") or p.name==".DS_Store":
                    continue
                if p.is_file() and not k.startswith(("Course-Manual-Module-","Appendix-")):
                    paths.add(k)
            return paths
        expected=shape(trust)|shape(company)
        for code in NAMES:
            bot=ROOT/"KnowledgeBase"/BOTS[code]
            self.assertEqual(shape(bot),expected)
            self.assertFalse((bot/"figures").exists())
            self.assertFalse(list(bot.rglob("*.webp")))
            self.assertFalse(list(bot.rglob("*.png")))
            for p in bot.glob("*.md"):
                self.assertNotRegex(p.read_text(), r"figures/|Syllabus-Module-|data:image/|!\[.*?\]\(")
            for name in re.findall(r"`([^`\n]+\.md)`",(bot/"Content.md").read_text()):
                self.assertTrue((bot/name).is_file(),name)

    def test_original_text_and_notes_remain_in_answer_files(self):
        for code in NAMES:
            folder=ROOT/"KnowledgeBase"/BOTS[code]
            data=read_inputs(code)
            for role,pattern in zip(CORE,("Syllabus.md","Appendix-*.md","Course-Manual-Module-*.md")):
                text="\n".join(p.read_text() for p in folder.glob(pattern))
                pages,notes,_=data[role]
                start=1 if role=="Syllabus" else 5
                end={"Course Manual":ANSWERS[code],"Appendices":91 if code=="CLI35" else len(pages)+1}.get(role,len(pages)+1)
                for n in range(start,end):
                    clean=pages[n].replace("\ufffe","-").strip()
                    if clean:
                        self.assertTrue(clean in text,(code,role,n))
                    for note in notes.get(str(n),[]):
                        self.assertTrue(note.replace("\ufffe","-") in text,(code,role,n,note[:8]))
                if role!="Syllabus":
                    seen=[int(n) for n in re.findall(r"(?m)^### PDF page (\d+)$",text)]
                    self.assertEqual(sorted(seen),[n for n in range(start,end) if pages[n].strip()])

    def test_reference_images_still_in_full_corpora(self):
        for code in NAMES:
            folder=ROOT/"KnowledgeBase"/NAMES[code]
            expected=197 if code=="CLI34" else 103
            actual={p.relative_to(folder).as_posix() for p in (folder/"figures").glob("*.webp")}
            refs=set()
            for path in folder.glob("*.md"):
                refs.update(re.findall(r"\((figures/[^)]+\.webp)\)",path.read_text()))
            self.assertEqual(len(actual),expected)
            self.assertEqual(actual,refs)
