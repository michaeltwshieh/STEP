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
        TASK="Explain how a trustee can assess risk tolerance using the questionnaire.",
        SOURCES=[("Course-Manual-Module-02-*.md","4.2 Risk tolerance","course_manual",60),
                 ("Appendix-23-*.md","Risk profile questionnaire","course_appendix",153)],
        SCENARIOS=[(1,1,"Appendix 10"),(2,2,"Appendix 23"),(3,3,"Appendix 2"),(4,4,"Appendix 3"),
                   (5,5,"Appendix 11"),(6,6,"premium"),(7,7,"Appendix 12"),(8,8,"Appendix 14"),
                   (9,9,"Appendix 16"),(10,10,"Appendix 19"),(11,11,"benchmark"),(12,12,"Appendix 21")],
        WRONG_ROUTES=["Appendix 20, Deed of gift","Appendix 21, Risk profile","Module 13,"]),
    "CLI35": dict(
        TASK="Distinguish beneficiary disclosure from the preparation of trust accounts.",
        SOURCES=[("Course-Manual-Module-10-*.md","Disclosure of trust-related information","course_manual",274),
                 ("Appendix-5-*.md","The purpose and use of trust accounts","course_appendix",75)],
        SCENARIOS=[(1,1,"Appendix 2"),(2,2,"proliferation"),(3,2,"dishonesty"),(4,3,"Appendix 6"),
                   (5,4,"Module 5"),(6,5,"Module 6"),(7,6,"Appendix 1"),(8,7,"likelihood"),
                   (9,8,"STEP"),(10,9,"Appendix 3"),(11,10,"Appendix 5"),(12,11,"FATF")],
        WRONG_ROUTES=["Module 9** for FATCA","Module 8** for entity-specific taxation","Module 12,"]),
}


def checks(code):
    config = dict(CASES[code], MANUAL_NOTES=209 if code=="CLI34" else 282,
                  APPENDIX_NOTES=NOTES[code]["Appendices"])
    return (HERE/"route_checks.py").read_text()+"\n"+"\n".join(
        f"{k} = {v!r}" for k,v in config.items())+"\n"


def guide(code):
    if code=="CLI35":
        intro = (HERE/"tax-guide.md").read_text()
    else:
        intro = f"""# {NAMES[code]}

**CLI34 · 2025 manual · Routing v2 practice package**

Use the 12 modules, 24 appendix documents including 22A, and the whole syllabus. The introduction is the first chapter of Module 1. The manual answer key is excluded.

- **Trustee authority** and **investment suitability** need separate checks. Begin with the instrument and relevant duties in Module 1, then use Module 2 and the relevant asset class as needed.
- **Risk profiling** uses Appendix 23. The policy examples in Appendices 22 and 22A have different objectives and constraints. Appendix 10 covers an investment manager's mandate.
- **Calculations** need the right period, units and denominator. Reconcile the course's numerical examples with the formula before applying them to new figures. Report unresolved contradictions.
"""
    return intro + f"""
## Practice

1. Open this folder as its own workspace.
2. Provide the full practice item, including the options, marks and exhibits available to you. Use anonymised facts.
3. Ask for the answer in the format required by the question, with a short, separate source check.

The assistant reads `AGENTS.md` and `CLAUDE.md`, uses [Content.md](Content.md) to select sources, then applies [routing-core.md](routing-core.md) and the [single-choice](section-a.md) or [written](section-b.md) instructions. Mixed items use both. The answer should include the requested workings and explain any material gap. Multiple-selection items cannot use the single-choice result field.

Page numbers mean one-based PDF positions in the named volume. The syllabus identifies outcomes. Editorial notes, reconstructed tables and formula transcriptions are aids to reading the original passages. A missing graph, conflicting term or incomplete form may limit an answer.

## Local checks

Run these commands from this folder with Python 3.10 or later. They use the standard library.

```sh
python3 -B routing-v2/scripts/check_package.py
python3 -B -m unittest discover -s routing-v2/tests -v
```

For each new question the assistant prepares a fresh `route-plan-v2.1` with `exam_code` set to `{code}` under [the course schema](routing-v2/schema/route-plan.schema.json). Older plans require a fresh review. Keep work in a private directory outside this folder. Stage `SOURCE-MANIFEST.json` at the working root, the question and exhibits at their declared relative paths and only the selected sources under their registered basenames. Use the original bytes. Set `WORK` to that root, `PLAN` to the completed plan and `REPORT` to a new report path.

```sh
python3 -B routing-v2/scripts/validate_route_plan.py "$PLAN" --source-root "$WORK" --output "$REPORT"
```

A `VALID` plan may still prohibit an answer. Check its render decision. The tests use synthetic inputs and check recorded evidence, page locations and internal consistency. They cannot assess all reasoning or award marks.

## Controlled testing

Opening a folder cannot enforce blind isolation. For a controlled attempt a trusted operator outside the answer session uses the separate repository command `course_build.blind answer --course {code}` with a reviewed question, permitted sources and a compatible local answer command. Only the launched process and sandboxed descendants receive the macOS filesystem policy. The harness supplies no model. In that process use `workflow/routing-v2/scripts/validate_route_plan.py` with `--source-root "$ROUTING_INPUT_ROOT/course"` and keep outputs under `ROUTING_OUTPUT_ROOT`. Record the question as `question/<filename>`. Stop on any failure. Lock outputs before independent marking.

This is a practice package. This course has no activation decision. The current assessment format and permission for AI use have not been verified.
"""


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def bundle(mapping):
    return digest(json.dumps(mapping,sort_keys=True,separators=(",",":")).encode())


def assemble(code):
    folder = ROOT/"KnowledgeBase"/NAMES[code]
    inputs = read_inputs(code)
    # The optional split archive was retired from the repository. Build directly
    # from the hash-checked conversions. If an archive is present, still reject
    # partial or altered copies rather than quietly trusting a stale source.
    require(not folder.is_symlink(), f"Linked archive: {folder}")
    if folder.exists():
        archive,_ = compose(code,inputs,slug)
        for name,body in archive.items():
            if name == "Content.md":  # The historic archive map is never a runtime input.
                continue
            path = folder/name
            require(path.is_file() and not path.is_symlink() and path.read_text()==body,
                    f"Split content mismatch: {path}")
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
    # Assemble the shared checks with this course's own scenarios.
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
    if not check_only:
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
