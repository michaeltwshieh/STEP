"""Build and verify a standalone V2 package before writing a new destination."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from split_corpus import slug
from .catalog import APPENDICES, BOTS, MODULES, NOTES
from .sources import NAMES, ROOT, require, target
from .split import compose, read_inputs
from .layout import flatten

HERE = Path(__file__).resolve().parent
CASES = {
    "CLI34": dict(
        TASK="Compare an investment policy with a risk questionnaire.",
        SOURCES=[("Course-Manual-Module-02-*.md","4.2 Risk tolerance","course_manual"),
                 ("Appendix-23-*.md","Risk profile questionnaire","course_appendix")],
        SCENARIOS=[(2,2,"Appendix 23"),(3,3,"Appendix 2"),(4,4,"Appendix 3"),
                   (8,8,"Appendix 14"),(9,9,"Appendix 16"),(10,10,"Appendix 19"),(12,12,"Appendix 21")],
        WRONG_ROUTES=["Appendix 20, Deed of gift","Appendix 21, Risk profile","Module 13,"]),
    "CLI35": dict(
        TASK="Distinguish beneficiary disclosure from the preparation of trust accounts.",
        SOURCES=[("Course-Manual-Module-10-*.md","Disclosure of trust-related information","course_manual"),
                 ("Appendix-5-*.md","Trust accounts","course_appendix")],
        SCENARIOS=[(1,1,"Appendix 2"),(4,3,"Appendix 6"),(5,4,"Module 5"),(6,5,"Module 6"),
                   (7,6,"Appendix 1"),(10,9,"Appendix 3"),(11,10,"Appendix 5"),(12,11,"FATF")],
        WRONG_ROUTES=["Module 9** for FATCA","Module 8** for entity-specific taxation","Module 12,"]),
}


def checks(code):
    config = dict(CASES[code], MANUAL_NOTES=209 if code=="CLI34" else 282,
                  APPENDIX_NOTES=NOTES[code]["Appendices"])
    return (HERE/"route_checks.py").read_text()+"\n"+"\n".join(
        f"{k} = {v!r}" for k,v in config.items())+"\n"


def guide(code):
    if code=="CLI35":
        return (HERE/"tax-guide.md").read_text()
    return f"""# {NAMES[code]}

**Routing v2 test package · {code} · 2025 manual**. Open this directory alone for ordinary practice. A direct workspace session is not a filesystem sandbox.

1. Read `AGENTS.md` and `CLAUDE.md`.
2. Supply one complete question, including marks, options and any attachments.
3. Use `Content.md` to select sources before reading passages.
4. Apply `routing-core.md` and the relevant Section A or B instructions.

## Sources

The package contains {len(MODULES[code])} modules, {len(APPENDICES[code])} appendix documents, one whole syllabus and embedded formula and table transcriptions. The introduction is the first chapter in the Module 1 file.
Use PDF positions for references. Page numbers printed on the page may differ. Check the module transcriptions for tables and calculations. Flag any unresolved layout ambiguity. If a diagram or external resource is missing, state the gap. The manual answer key, transcript, learner journey and other courses are outside the package.

## Local verification

Run from this directory using Python 3.10 or later. These checks use the standard library. The optional hard-isolation harness also uses macOS sandbox-exec and Command Line Tools Python.

```sh
python3 -B routing-v2/scripts/check_package.py
python3 -B -m unittest discover -s routing-v2/tests -v
```

Keep working files outside this clean distribution. To validate a plan with a question file, prepare a fresh local working directory containing the source manifest, selected files at their registered paths and a separate question file. Use the same relative names in the plan. The validator checks the source root given by `--source-root`. Keep scratch files private and do not store candidate details.

```sh
python3 -B routing-v2/scripts/validate_route_plan.py "$PLAN" --source-root "$WORK" --output "$REPORT"
```

`PLAN` and `REPORT` are the paths for the JSON plan and validation result. `WORK` is the working directory. The plan must specify `exam_code` as `{code}`. Use `routing-v2/schema/route-plan.schema.json` for the exact fields. The test fixture demonstrates the structure. Do not use a test plan as an answer.

## Limits

The original Company Law V2 candidate received a **NO-GO** after critical errors in blind testing. This independent adaptation has no activation decision. Structural checks cannot establish correct issue selection, accurate calculations or examiner marks. Confirm the assessment rules and any permitted assistance independently.
"""


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def bundle(mapping):
    return digest(json.dumps(mapping,sort_keys=True,separators=(",",":")).encode())


def assemble(code):
    folder = ROOT/"KnowledgeBase"/NAMES[code]
    inputs = read_inputs(code)
    expected,_ = compose(code,inputs,slug)
    for name,body in expected.items():
        path = folder/name
        require(not path.is_symlink() and path.read_text()==body, f"Split content mismatch: {path}")
    expected,_ = compose(code,inputs,slug,answer_only=True)
    content = flatten(code,inputs,expected)
    routes = (HERE/"routes"/(code+".md")).read_text().split("\n",1)[1].strip()
    content = content.replace("## Known source and index warnings",routes+"\n\n## Known source and index warnings")
    # PDFium/Docling occasionally use a noncharacter for a line-break hyphen.
    sources = {name:body.replace("\ufffe","-").encode() for name,body in expected.items()}
    runtime = HERE/"runtime"/code
    workflow = {p.relative_to(runtime).as_posix():p.read_bytes() for p in sorted(runtime.rglob("*"))
                if p.is_file() and p.suffix in {".md",".py",".json"}}
    sources["submission-checklist.md"] = workflow.pop("submission-checklist.md")
    workflow["Content.md"] = content.replace("\ufffe","-").encode()
    workflow["README.md"] = guide(code).encode()
    # Keep the original Trusts test tree. Include subject regressions in its package tests.
    test = "routing-v2/tests/test_check_package.py"
    prefix,entrypoint=workflow[test].split(b'if __name__ == "__main__":')
    workflow[test]=prefix+checks(code).encode()+b'\nif __name__ == "__main__":'+entrypoint
    manifest = dict(schema="exam-routing-v2-source-manifest-v2", exam_code=code, course=NAMES[code],
                    module_count=len(MODULES[code]), appendix_count=sum(name.startswith("Appendix-") for name in sources),
                    has_introduction=code=="CLI34")
    for key,group in (("",sources),("workflow_",workflow)):
        hashes={name:digest(data) for name,data in group.items()}
        manifest[key+"files"] = hashes
        manifest[key+"bundle_sha256"] = bundle(hashes)
    return {**sources,**workflow,"SOURCE-MANIFEST.json":(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode()}


def put(dest,files):
    dest.mkdir()
    for name,blob in files.items():
        path = dest/name
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as out:
            out.write(blob)


def verify(folder):
    for args in (["routing-v2/scripts/check_package.py"],["-m","unittest","discover","-s","routing-v2/tests"]):
        subprocess.run([sys.executable,"-B",*args],cwd=folder,check=True)


def build(code,check_only=False):
    dest = target("KnowledgeBase",BOTS[code])
    files = assemble(code)
    with tempfile.TemporaryDirectory(prefix=code+"-check-") as temp:
        stage = Path(temp)/"package"
        put(stage,files)
        verify(stage)
    if not check_only:
        put(dest,files)
        verify(dest)
        print(dest)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("course",choices=NAMES)
    parser.add_argument("--check-only",action="store_true")
    args=parser.parse_args()
    build(args.course,args.check_only)
