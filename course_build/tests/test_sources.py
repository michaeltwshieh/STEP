"""Compare derived files with the downloaded editions, without writing any output."""
from collections import Counter
import io
import json
import re
import unittest

from PIL import Image
import pypdfium2 as pdfium

from course_build.catalog import MODULES, sections, BOTS
from course_build.sources import CORE, ROOT, NAMES, inspect
from course_build.convert import compact, trim, verify_start
from course_build.split import read_inputs, compose, render
from split_corpus import slug
from course_build.package import assemble


class SourceTests(unittest.TestCase):
    def test_page_text_and_boundaries(self):
        # A second PDFium API reads the full page rectangle. Superscript
        # numbers can join a date, so compare alphanumeric character counts.
        for code in NAMES:
            records = inspect(code)
            data = read_inputs(code)
            for role in CORE:
                pages, notes, stats = data[role]
                starts = {p:k for p,k,_ in sections(code,role)}
                path = ROOT/"Materials"/NAMES[code]/records[role]["filename"]
                with pdfium.PdfDocument(str(path)) as pdf:
                    for n,md in pages.items():
                        with self.subTest(code=code,role=role,page=n):
                            raw = pdf[n-1].get_textpage().get_text_bounded().replace("\r","")
                            if n in starts:
                                verify_start(role,starts[n],raw)
                            source = trim(raw,role) if n>=min(starts) else raw
                            if not md:
                                self.assertFalse(source.strip())
                                continue
                            output=md+" "+" ".join(notes.get(str(n),[]))
                            self.assertFalse(Counter(compact(source))-Counter(compact(output)))
                            self.assertNotRegex(md, r"(?m)^(?:- |\d+\. )?y ")

    def test_transcript_and_learner_journey(self):
        for code in NAMES:
            folder=ROOT/"Markdown"/(code+"-supplemental")
            meta=json.loads((folder/"sources.json").read_text())
            current=inspect(code)
            self.assertEqual(meta,{r:current[r] for r in ("Transcript","Learner Journey")})
            parts=sorted(folder.glob("Transcript-Module-*.md"))
            self.assertEqual(len(parts),len(MODULES[code]))
            text="\n".join(p.read_text() for p in parts)
            self.assertEqual(len(re.findall(r"(?m)^## Session ",text)),50)
            for role in meta:
                with pdfium.PdfDocument(str(ROOT/"Materials"/NAMES[code]/meta[role]["filename"])) as pdf:
                    if role=="Learner Journey":
                        self.assertIn(compact(pdf[0].get_textpage().get_text_bounded()),
                                      compact((folder/"Learner Journey.md").read_text()))
                        continue
                    pages = re.split(r"(?m)^### PDF page (\d+)\n",text)
                    actual = dict(zip(map(int,pages[1::2]),pages[2::2]))
                    for n in range(5,len(pdf)+1):
                        raw=pdf[n-1].get_textpage().get_text_bounded().replace("\r","")
                        if n%2==0 and raw.startswith(str(n)+"\nSTEP Advanced Certificate"):
                            raw="\n".join(raw.splitlines()[2:])
                        self.assertIn(compact(raw),compact(actual.get(n,"")), (code,n))

    def test_rendering_files(self):
        for code in NAMES:
            folder=ROOT/"KnowledgeBase"/NAMES[code]
            if folder.exists():
                images=list((folder/"figures").glob("*.webp"))
            else:
                # The split archive is optional. Exercise the real PDF renderer
                # in memory, without creating any solution files in KnowledgeBase.
                _,figures=compose(code,read_inputs(code),slug)
                images=[io.BytesIO(blob) for blob in render(code,figures).values()]
            self.assertTrue(images)
            for p in images:
                with Image.open(p) as im:
                    self.assertEqual(im.format,"WEBP")
                    self.assertGreater(min(im.size),900)
                    im.verify()

    def test_bots_match_current_sources_and_templates(self):
        for code in NAMES:
            bot=ROOT/"KnowledgeBase"/BOTS[code]
            if not bot.exists():
                self.skipTest("Package not built yet")
            for name,expected in assemble(code).items():
                self.assertEqual((bot/name).read_bytes(),expected,name)
