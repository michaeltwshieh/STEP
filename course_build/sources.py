"""Identifiers for the two 2025 manuals. Never rename the downloaded PDFs."""
from pathlib import Path
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
NAMES = {
    "CLI34": "STEP Advanced Certificate in Trustees' Duties - Investment and Management of the Trust Fund",
    "CLI35": "STEP Advanced Certificate in Principles of International Taxation, AML and Compliance (International)",
}
IDS = {
    "CLI34": {"Course Manual": (16282, 386), "Appendices": (16306, 155), "Syllabus": (16370, 18),
              "Transcript": (16404, 103), "Learner Journey": (19657, 1)},
    "CLI35": {"Course Manual": (16213, 387), "Appendices": (16345, 94), "Syllabus": (16323, 14),
              "Transcript": (16406, 104), "Learner Journey": (19659, 1)},
}
CORE = ("Syllabus", "Appendices", "Course Manual")


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(code):
    import pypdfium2 as pdfium
    folder = ROOT / "Materials" / NAMES[code]
    files = list(folder.glob("*.pdf"))
    require(len(files) == 5 and not list(folder.glob("*.download")), f"Incomplete or extra PDFs: {folder}")
    records = {}
    for role, (num, count) in IDS[code].items():
        found = [p for p in files if re.match(rf"{code}\s*-\s*{num}\b", p.name)]
        require(len(found) == 1 and not found[0].is_symlink(), (role, found))
        path = found[0]
        with pdfium.PdfDocument(str(path)) as pdf:
            require(len(pdf) == count, path)
            cover = " ".join(pdf[0].get_textpage().get_text_bounded().split())
            if role in CORE:
                require(role.lower() in cover.lower() and
                        ("Trustees" if code == "CLI34" else "Taxation") in cover, cover)
            records[role] = dict(filename=path.name, pages=count, sha256=sha(path))
    return records


def target(parent, name):
    base = ROOT / parent
    dest = base / name
    require(base.is_dir() and not base.is_symlink() and not dest.exists()
            and not dest.is_symlink() and dest.parent == base, f"Unsafe or existing output: {dest}")
    return dest


def write(path, data):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(data)
