"""Prepare a complete, page-checked corpus in memory before creating its destination."""
import io
import json
import re

from .catalog import MODULES, APPENDICES, NOTES, WARNINGS, TAX_EXTERNAL_REFERENCE, sections
from .sources import CORE, NAMES, ROOT, inspect, require, sha, target, write

ANSWERS_FILE = "Course-Manual-Self-Assessment-Answers.md"


def outline_entries(code, page, text):
    """Index practice prompts and restore run-in headings without changing the source."""
    for line in text.splitlines():
        if line.startswith("## "):
            heading = " ".join(line[3:].split())
            heading = re.sub(r"^(\d+(?:\.\d+)+)(?=[A-Z])", r"\1 ", heading)
            if re.match(r"\d+(?:\.\d+)*\.? .+|(?:Example|Task) \d|(?:Module \d+: )?Self-assessment questions", heading):
                yield f"- {heading} · p. {page}"
        elif code == "CLI35" and page in (70,71) and re.match(r"1\.6\.[123] The UWO ",line):
            # These numbered scenarios are inline paragraphs in the PDF.
            yield f"- {line.strip()} · p. {page}"


def split_pages(text, count):
    chunks = re.split(r"(?m)^<!-- PDF page (\d+) -->$", text)
    require(not chunks[0].strip() and list(map(int,chunks[1::2])) == list(range(1,count+1)),
            "Incomplete or unordered page markers")
    return dict(enumerate((part.strip() for part in chunks[2::2]),1))


def read_inputs(code):
    folder = ROOT/"Markdown"/NAMES[code]
    require(folder.is_dir() and not folder.is_symlink(), folder)
    records = inspect(code)
    audit = json.loads((folder/"coverage.json").read_text())
    require(audit["inputs"] == records, "Source PDFs changed since conversion")
    paths = {r+".md" for r in CORE} | {r+".footnotes.json" for r in NOTES[code]}
    require(set(audit["files"]) == paths, "Incomplete converted input list")
    for name in paths:
        path = folder/name
        require(path.is_file() and not path.is_symlink() and sha(path)==audit["files"][name], path)
    inputs = {}
    for role in CORE:
        count = records[role]["pages"]
        pages = split_pages((folder/(role+".md")).read_text(),count)
        stats = audit["pages"][role]
        require(set(map(int,stats))==set(pages), "Missing coverage data")
        notes = {}
        if role in NOTES[code]:
            notes = json.loads((folder/(role+".footnotes.json")).read_text())
            numbers = []
            for page, items in notes.items():
                for item in items:
                    number = int(item.split(".")[0])
                    require(f"[{number}]" in pages[int(page)] and len(item)>4, (role,page,number))
                    numbers.append(number)
            require(numbers == list(range(1,NOTES[code][role]+1)), role+" footnote gap")
        for n, text in pages.items():
            require(text or stats[str(n)]["method"] == "furniture", (role,n))
        inputs[role] = pages, notes, stats
    return inputs


def filename(role, label, title, slug):
    if role == "Appendices":
        return f"Appendix-{label}-{slug(title)}.md"
    if role == "Syllabus":
        return f"Syllabus-Module-{int(label):02}.md"
    if label == "Answers":
        return ANSWERS_FILE
    if label == "Introduction":
        return "Course-Manual-Introduction.md"
    return f"Course-Manual-Module-{int(label):02}-{slug(title)}.md"


def compose(code, inputs, slug, *, answer_only=False):
    # Keep all original boundaries, even for excluded chapters. Truncating
    # the boundary list would append the solutions to the previous file.
    withheld = {"7", "8"} if answer_only and code=="CLI35" else set()
    files, figures, index, syllabus = {}, {}, [], []
    for role in CORE:
        pages, notes, stats = inputs[role]
        rows = sections(code,role)
        for j,(a,label,title) in enumerate(rows):
            b = rows[j+1][0]-1 if j+1<len(rows) else len(pages)
            if answer_only and (label=="Answers" or (role=="Appendices" and label in withheld)):
                continue
            path = filename(role,label,title,slug)
            require(path not in files and a<=b and pages[a], (role,a,path))
            kind = "Appendix" if role=="Appendices" else "Module"
            part = f"{kind} {label}" if label[0].isdigit() else label
            heading = f"{part} — {title}"
            if role=="Syllabus":
                heading = "Syllabus — " + heading
                syllabus.append(f"- [{part} — {title}]({path}) · PDF pp. {a}–{b}")
            lines = [f"# {heading}", f"Source · {role} · PDF pp. {a}–{b}"]
            refs, outline = [], []
            for n in range(a,b+1):
                text = pages[n]
                if not text:
                    continue
                lines += [f"### PDF page {n}", text]
                if stats[str(n)]["visual"]:
                    prefix = "manual" if role=="Course Manual" else "appendix"
                    image = f"figures/{prefix}-{n:03}.webp"
                    figures[image] = role,n
                    lines.append(f"[Check original page layout, PDF p. {n}]({image})")
                refs.extend(f"{note}  *(PDF p. {n})*" for note in notes.get(str(n),[]))
                if role == "Course Manual":
                    outline.extend(outline_entries(code,n,text))
            if refs:
                lines += ["## Footnotes",*refs]
            files[path] = "\n\n".join(lines)+"\n"
            if role=="Course Manual" and label!="Answers":
                if label.isdigit():
                    require(outline and re.search(r"self.assessment questions",files[path],re.I), path)
                index.append((label,heading,path,a,b,outline))
            if role=="Syllabus":
                require("purpose" in files[path].lower() and "by the end" in files[path].lower(),path)
    files["Syllabus.md"] = "\n".join(["# Syllabus — "+NAMES[code],"",
        "Use the outcomes to select the relevant manual sections. Page numbers refer to the syllabus PDF.",
        "",*syllabus,"","## Introduction","",inputs["Syllabus"][0][2],""])
    doc = ["# Content — "+NAMES[code],"","## Map contract","",
           "Use this map before opening sources. Decide which issues and conditions apply independently. "
           "Only passages in the selected files support an answer. Page numbers are 1-based PDF positions. "
           "Check linked layouts for figures, symbols and column alignment. Bracketed numbers point to the file’s footnotes. "
           "Use `Syllabus.md` for the outcome index.","","## Module ownership","",
           "| Module | Starting cues | Candidate appendices |","|---|---|---|"]
    used = set()
    for i,(_,_,title,cues,apps) in enumerate(MODULES[code],1):
        apps = " ".join(k for k in apps.split() if k not in withheld)
        doc.append(f"| {i} · {title} | {cues} | {', '.join(apps.split()) or '—'} |")
        used.update(apps.split())
    require(used == {k for _,k,_ in APPENDICES[code]} - withheld, "Unrouted appendix")
    warnings = WARNINGS[code]
    if withheld:
        warnings = ("Use Module 6 for FATCA Tasks 6.1–6.4 (manual PDF pp. 174–176) and CRS Tasks 6.5–6.8 (pp. 187–189). "
                    "Separate self-assessment questions start on p. 191. "
                    "The worked solutions are evaluator-only and excluded from this package.\n"
                    + TAX_EXTERNAL_REFERENCE)
    doc.extend(["","## Known source and index warnings","","- "+warnings,"",
                "## Appendix file registry",""])
    for _,label,title in APPENDICES[code]:
        if label in withheld:
            continue
        path = filename("Appendices",label,title,slug)
        markers = re.findall(r"(?m)^### PDF page (\d+)$",files[path])
        span = ("p. "+markers[0] if len(markers)==1 else f"pp. {markers[0]}–{markers[-1]}")
        doc.append(f"- **Appendix {label}** — {title} · `{path}` · Appendix PDF {span}")
    doc.extend(["","## Module file index and section outlines",""])
    for label,heading,path,a,b,outline in index:
        doc.extend([f"### {heading}",""])
        if label.isdigit():
            doc.extend([f"File: `{path}`","",f"Syllabus: `Syllabus-Module-{int(label):02}.md`"])
        else:
            doc.append(f"Introduction: `{path}`")
        doc.extend(["",f"Manual PDF pp. {a}–{b}","",*outline,""])
    files["Content.md"] = "\n".join(doc)
    return files, figures


def render(code, figures):
    import pypdfium2 as pdfium
    records = inspect(code)
    images = {}
    for role in ("Course Manual","Appendices"):
        with pdfium.PdfDocument(str(ROOT/"Materials"/NAMES[code]/records[role]["filename"])) as pdf:
            for name,(kind,n) in figures.items():
                if kind!=role:
                    continue
                bitmap = pdf[n-1].render(scale=2)
                buf = io.BytesIO()
                bitmap.to_pil().save(buf, "WEBP", quality=86, method=2)
                images[name] = buf.getvalue()
                bitmap.close()
    require(set(images)==set(figures), "Missing page rendering")
    return images


def build(code, slug):
    dest = target("KnowledgeBase", NAMES[code])
    inputs = read_inputs(code)
    files, figures = compose(code, inputs, slug)
    images = render(code, figures)
    dest.mkdir()
    (dest/"figures").mkdir()
    for name,data in files.items():
        write(dest/name,data)
    for name,data in images.items():
        with (dest/name).open("xb") as stream:
            stream.write(data)
    print(code, len(files), "Markdown files and",len(images),"page references in",dest)
