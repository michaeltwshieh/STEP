"""Check the delivered folders, independently of the package generator."""
import json
import re
import unittest

from course_build.catalog import BOTS, ANSWERS
from course_build.sources import ROOT,NAMES,CORE
from course_build.split import read_inputs, compose
from split_corpus import slug


class LayoutTests(unittest.TestCase):
    def test_runtime_tree_and_references(self):
        def shape(folder):
            paths=set()
            for p in folder.rglob("*"):
                k=p.relative_to(folder).as_posix()
                if k.split("/")[0] in ("drafts","output","tmp") or p.name==".DS_Store":
                    continue
                if p.is_file() and not k.startswith(("Course-Manual-Module-","Appendix-")):
                    paths.add(k)
            return paths
        expected={"SOURCE-MANIFEST.json","Syllabus.md","README.md","AGENTS.md","CLAUDE.md",
                  "Content.md","routing-core.md","section-a.md","section-b.md","submission-checklist.md",
                  "routing-v2/schema/route-plan.schema.json"}
        for tool in ("check_package","validate_route_plan","isolation_harness"):
            expected.update({f"routing-v2/scripts/{tool}.py",f"routing-v2/tests/test_{tool}.py"})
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
                chunks={}
                page_notes={}
                for document in folder.glob(pattern):
                    main,_,endnotes=document.read_text().partition("\n## Footnotes\n")
                    fragments=re.split(r"(?m)^### (?:Syllabus )?PDF page (\d+)$",main)
                    for marker,chunk in zip(fragments[1::2],fragments[2::2]):
                        number=int(marker)
                        self.assertNotIn(number,chunks,(code,role,document.name,marker))
                        chunks[number]=chunk
                        page_notes[number]=endnotes
                pages,notes,_=data[role]
                start=1 if role=="Syllabus" else 5
                end={"Course Manual":ANSWERS[code],"Appendices":91 if code=="CLI35" else len(pages)+1}.get(role,len(pages)+1)
                for n in range(start,end):
                    clean=pages[n].replace("\ufffe","-").strip()
                    if clean:
                        self.assertIn(clean,chunks[n],(code,role,n))
                    for note in notes.get(str(n),[]):
                        self.assertIn(note.replace("\ufffe","-")+f"  *(PDF p. {n})*",page_notes[n],
                                      (code,role,n,note[:8]))
                self.assertEqual(sorted(chunks),[n for n in range(start,end) if pages[n].strip()])

    def test_reference_images_match_full_split(self):
        for code in NAMES:
            folder=ROOT/"KnowledgeBase"/NAMES[code]
            expected=197 if code=="CLI34" else 103
            files,figures=compose(code,read_inputs(code),slug)
            actual=set(figures)
            if folder.exists():
                self.assertEqual(actual,{p.relative_to(folder).as_posix() for p in (folder/"figures").glob("*.webp")})
                files={path.name:path.read_text() for path in folder.glob("*.md")}
            refs=set()
            for body in files.values():
                refs.update(re.findall(r"\((figures/[^)]+\.webp)\)",body))
            self.assertEqual(len(actual),expected)
            self.assertEqual(actual,refs)
