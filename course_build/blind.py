"""Trusted local operator for one blind candidate. Run outside the answering process."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

from .catalog import BOTS
from .sources import ROOT, NAMES, require


def load(bot):
    scripts = bot / "routing-v2" / "scripts"
    subprocess.run([sys.executable, "-B", str(scripts / "check_package.py")],
                   check=True, stdout=subprocess.DEVNULL)
    spec = importlib.util.spec_from_file_location("isolated_operator", scripts / "isolation_harness.py")
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    return harness


def course_registry(bot, harness, course):
    registry = json.loads((bot / "SOURCE-MANIFEST.json").read_text(encoding="utf-8"))
    require(course in NAMES and registry.get("exam_code") == harness.EXAM_CODE == course
            and registry.get("course") == NAMES[course],
            f"Selected course {course} does not match the package manifest and harness")
    return registry


def answer(bot, run, question, names, command, *, course=None):
    h = load(bot)
    registry = course_registry(bot, h, h.EXAM_CODE if course is None else course)
    require(sys.platform == "darwin" and command, "A local macOS answer command is required")
    require(question.suffix.lower() in (".txt", ".md") and question.is_file() and not question.is_symlink(),
            "Supply a reviewed, question-only text or Markdown file")
    require(question.read_text(encoding="utf-8").strip(), "Question file is empty")
    require(names and len(names) == len(set(names)) and all(
        name in registry["files"] and Path(name).name == name and name != "submission-checklist.md"
        for name in names
    ), "Use distinct registered course source basenames only")
    require(not run.resolve().is_relative_to(ROOT), "Use a new private run directory outside this repository")
    run.mkdir(mode=0o700, exist_ok=False)
    workflow = [bot / n for n in ("AGENTS.md", "CLAUDE.md", "README.md", "Content.md",
                                  "routing-core.md", "section-a.md", "section-b.md", "submission-checklist.md")]
    sources = [bot / n for n in names]
    workspace = Path(os.path.commonpath([bot.resolve(), question.resolve()]))
    manifest = h.prepare_answer_inputs(run, workspace, "solo", question, workflow, sources,
                                       include_validator=True)
    h.run_answer(run, "solo", command, [item["virtual_path"] for item in manifest["files"]])
    paths = h.run_paths(run, "solo")
    for path in sorted(paths["output"].rglob("*")):
        if path.is_symlink():
            raise h.HarnessError("refusing linked answer output")
        if path.is_file() and "tmp" not in path.relative_to(paths["output"]).parts:
            h.stage_output(run, "solo", path)
    lock = h.lock_answers(run, ["solo"])
    require(lock["state"] == "LOCKED" and h.isolation_report(run)["status"] == "PASS", "lock failed")
    print("LOCKED", run / "answer-lock.json")


def evaluate(bot, run, corpus, label=None, *, course="CLI35", files=None):
    h = load(bot)
    course_registry(bot, h, course)
    require((run / "answer-lock.json").is_file(), "Cannot prepare evaluator material before answer hash lock")
    if files:
        require(label is None and corpus is not None, "Use --marking-dir with --evaluation-file")
        require(all(name and Path(name).name == name and name != ".." for name in files),
                "Use evaluation file basenames within --marking-dir")
        matches = [corpus / name for name in files]
    else:
        require(course == "CLI35" and label in ("7", "8"), "Expected CLI35 evaluator appendix 7 or 8")
        if corpus is None:
            corpus = ROOT / "KnowledgeBase" / NAMES["CLI35"]
        matches = list(corpus.glob(f"Appendix-{label}-Solutions-*.md"))
        require(len(matches) == 1,
                f"Expected one separate CLI35 Appendix {label} solution file in {corpus}, found {len(matches)}. "
                "Use --marking-dir to select a separate folder containing the approved evaluator file.")
    result = h.prepare_evaluator_inputs(run, corpus, matches)
    print(result["state"], run / "evaluator-inputs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="phase", required=True)
    start = sub.add_parser("answer")
    start.add_argument("--question", type=Path, required=True)
    start.add_argument("--source", action="append", required=True)
    start.add_argument("command", nargs=argparse.REMAINDER)
    finish = sub.add_parser("evaluate", help="Prepare marking files for a locked attempt")
    finish.add_argument("--marking-dir", type=Path, help="Separate folder containing approved marking files")
    selection = finish.add_mutually_exclusive_group(required=True)
    selection.add_argument("--appendix", choices=("7", "8"), help="CLI35 FATCA or CRS split solution")
    selection.add_argument("--evaluation-file", action="append", metavar="BASENAME",
                           help="File in --marking-dir, repeat to include more than one")
    for part in (start, finish):
        part.add_argument("--course", choices=tuple(BOTS), default="CLI35")
        part.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    bot = ROOT / "KnowledgeBase" / BOTS[args.course]
    try:
        if args.phase == "answer":
            command = args.command[1:] if args.command[:1] == ["--"] else args.command
            answer(bot, args.run, args.question, args.source, command, course=args.course)
        else:
            evaluate(bot, args.run, args.marking_dir, args.appendix,
                     course=args.course, files=args.evaluation_file)
    except (ValueError, OSError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
