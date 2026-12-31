"""Reconcile page-level Docling Markdown with the original digital text layer."""
import argparse
from collections import Counter
import html
import json
import re
import unicodedata

import pypdfium2 as pdfium

from text_cleanup import clean_markdown
from .catalog import NOTES, sections
from .sources import CORE, NAMES, ROOT, inspect, require, target, write, sha


def normal(s):
    return unicodedata.normalize("NFKC", html.unescape(s)).replace("\x02", "-").replace("\xad", "")


def words(s):
    return Counter(re.findall(r"[a-z]+|\d+", normal(s).lower()))


def extract(page):
    """Use the printed number column, not running headers, to locate notes.

    In these editions the first digit is ~4.6pt high at x=114pt. Indented
    numbered lists in a note are continuations. Some titles follow the notes
    in PDF reading order. Recover those separately.
    """
    tp = page.get_textpage()
    raw = tp.get_text_range()
    starts = []
    for m in re.finditer(r"(?m)^(\d{1,3})\.\s+", raw):
        x, y, _, top = tp.get_charbox(m.start())
        if 110 < x < 120 and 4 < top - y < 5.5:
            starts.append(m.start())
    notes = []
    if starts:
        end = re.search(r"(?m)^(?:Module \d+:|Appendix \d+[A-Z]?:)", raw[starts[-1]:])
        stop = starts[-1] + end.start() if end else len(raw)
        for a,b in zip(starts, starts[1:] + [stop]):
            notes.append(" ".join(normal(raw[a:b]).split()))
        # Delimit superscripts before collapsing text (2001 + note 7 must
        # never become the year 20017). Heading references use larger type.
        refs = []
        for note in notes:
            num = note.split(".")[0]
            hits = list(re.finditer(num + r"(?!\d)", raw[:starts[0]]))
            small = [m for m in hits if 3.7 < tp.get_charbox(m.start())[3] -
                     tp.get_charbox(m.start())[1] < 4.3]
            attached = [m for m in hits if m.start() and not raw[m.start()-1].isspace()]
            choices = small or attached
            require(bool(choices), (num, note[:40]))
            refs.append(choices[0].span())
        raw = raw[:starts[0]] + raw[stop:]
        for a,b in sorted(refs, reverse=True):
            raw = raw[:a] + "[" + raw[a:b] + "]" + raw[b:]
    return normal(raw).replace("\r", ""), notes


def trim(raw, role):
    lines = raw.strip().splitlines()
    if role != "Syllabus":
        # The running header comes before or after the page number.
        if len(lines)>1 and re.match(r"^(?:Module \d+|Introduction:|Appendix \d+)", lines[0]):
            for i in range(1, min(5, len(lines))):
                if lines[i].strip().isdigit():
                    lines = lines[i:]
                    break
        if lines and lines[0].strip().isdigit():
            lines.pop(0)
        if lines and lines[0].startswith("STEP Advanced Certificate in "):
            lines.pop(0)
    else:
        if lines and lines[0].startswith("STEP Advanced Certificate in "):
            lines = lines[next((i for i,s in enumerate(lines) if s.startswith("Module ")),0):]
    return re.sub(r"(?m)^(?:y|•) ", "- ", "\n".join(lines)).strip()


def compact(s):
    return "".join(re.findall(r"[a-z0-9]+", normal(s).lower()))


def reconcile(raw, md, notes, role):
    body = trim(raw, role)
    md = normal(md).replace("<!-- image -->", "").strip()
    if not body:
        return "", "furniture"
    md = clean_markdown(md)
    # Compare bags of words including repetitions and numbers. Fall back for
    # dropped labels, spliced notes, unmatched numeric values or damaged text.
    source = words(body)
    actual = words(md)
    missing = source - actual
    extra = actual - source
    if (missing or notes or (extra and role != "Syllabus") or any(x.isdigit() for x in extra)
            or not md or "�" in md):
        headings = {compact(h) for h in re.findall(r"(?m)^## (.+)$", md)}
        lines = []
        source_lines = [s.strip() for s in body.splitlines()]
        i = 0
        while i < len(source_lines):
            line = source_lines[i]
            for count in (3, 2, 1):
                candidate = " ".join(source_lines[i:i+count])
                if candidate and compact(candidate) in headings:
                    line = "\n## " + candidate + "\n"
                    i += count - 1
                    break
            lines.append(line)
            i += 1
        return clean_markdown(re.sub(r"\n{3,}", "\n\n", "\n".join(lines))).strip(), "text-layer"
    return md, "docling"


def marker(n):
    return f"<!-- PDF page {n} -->"


def load_docling(code, role, count):
    folder = ROOT / "Markdown" / (code + "-docling")
    pages = {}
    for path in sorted(folder.glob(role + "-*.json")):
        batch = json.loads(path.read_text())
        require(not set(batch).intersection(pages), path)
        pages.update(batch)
    require(set(map(int, pages)) == set(range(1,count+1)), (role, len(pages), count))
    return pages


def verify_start(role, label, raw):
    prefix = "Appendix" if role == "Appendices" else "Module"
    pattern = {"Introduction": "Introduction:", "Answers": "All Modules:"}.get(label, rf"{prefix}\s+{label}\b")
    require(re.search(pattern, raw), (role, label, raw[:90]))


def process(code, role, info):
    data = load_docling(code, role, info["pages"])
    starts = {n:k for n,k,_ in sections(code, role)}
    pieces, by_page, quality, nums = [], {}, {}, []
    with pdfium.PdfDocument(str(ROOT/"Materials"/NAMES[code]/info["filename"])) as pdf:
        for n in range(1, len(pdf)+1):
            page = pdf[n-1]
            raw, notes = extract(page)
            if n in starts:
                verify_start(role, starts[n], raw)
            md = data[str(n)]
            if n < min(starts):
                text, method = raw.strip(), "front-matter"
            else:
                text, method = reconcile(raw, md, notes, role)
            if notes:
                by_page[n] = notes
                nums.extend(int(s.split(".")[0]) for s in notes)
            require(not (words(trim(raw, role)) - words(text)), (role,n))
            require("�" not in text and "\x00" not in text, (role,n))
            # Preserve the source layout for diagrams, complex tables and calculations.
            visual = (role != "Syllabus" and n >= min(starts) and
                      ("|" in md or "=" in raw or "<!-- image -->" in md or
                       "formula" in md.lower() or bool(re.search(r"[÷×√∑]", raw)) or
                       len(list(page.get_objects(filter=[pdfium.raw.FPDF_PAGEOBJ_PATH]))) > 35))
            quality[n] = dict(method=method, visual=visual, tokens=words(trim(raw,role)).total())
            pieces.append(marker(n) + "\n\n" + text)
            page.close()
    require(nums == list(range(1, NOTES[code].get(role,0)+1)), (role, "footnote sequence", nums))
    return "\n\n".join(pieces)+"\n", by_page, quality


def main(code):
    dest = target("Markdown", NAMES[code])
    records = inspect(code)
    require(records == json.loads((ROOT/"Markdown"/(code+"-docling")/"inputs.json").read_text()), "PDF changed")
    result = {role: process(code, role, records[role]) for role in CORE}
    dest.mkdir()
    stats = {}
    for role, (text, notes, quality) in result.items():
        write(dest/(role+".md"), text)
        if notes:
            write(dest/(role+".footnotes.json"), json.dumps(notes, ensure_ascii=False, indent=2))
        stats[role] = quality
        print(code, role, Counter(q["method"] for q in quality.values()), "visuals",sum(q["visual"] for q in quality.values()))
    files = {p.name:sha(p) for p in dest.iterdir()}
    write(dest/"coverage.json", json.dumps(dict(inputs=records, files=files, pages=stats), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("course", choices=NAMES)
    main(parser.parse_args().course)
