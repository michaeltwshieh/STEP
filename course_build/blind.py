"""Trusted local operator for one blind candidate. Run outside the answering process."""
import argparse
import importlib.util
from pathlib import Path
import os
import subprocess
import sys

from .catalog import BOTS
from .sources import ROOT, NAMES, require


def load(bot):
    scripts = bot/"routing-v2"/"scripts"
    subprocess.run([sys.executable,"-B",str(scripts/"check_package.py")],check=True,stdout=subprocess.DEVNULL)
    spec = importlib.util.spec_from_file_location("isolated_operator", scripts/"isolation_harness.py")
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    return harness


def answer(bot, run, question, names, command):
    h = load(bot)
    require(sys.platform == "darwin" and command, "A local macOS answer command is required")
    require(question.suffix.lower() in (".txt",".md") and question.is_file() and not question.is_symlink(),
            "Supply a reviewed, question-only text or Markdown file")
    require(all(Path(name).name==name and name.endswith(".md") for name in names),
            "Use registered source basenames only")
    require(not run.resolve().is_relative_to(ROOT), "Use a new private run directory outside this repository")
    run.mkdir(mode=0o700,exist_ok=False)
    workflow = [bot/n for n in ("AGENTS.md","CLAUDE.md","Content.md","routing-core.md","section-a.md","section-b.md")]
    sources = [bot/n for n in names]
    workspace = Path(os.path.commonpath([bot.resolve(),question.resolve()]))
    manifest = h.prepare_answer_inputs(run,workspace,"solo",question,workflow,sources)
    h.run_answer(run,"solo",command,[item["virtual_path"] for item in manifest["files"]])
    paths = h.run_paths(run,"solo")
    for path in sorted(paths["output"].rglob("*")):
        if path.is_symlink():
            raise h.HarnessError("refusing linked answer output")
        if path.is_file() and "tmp" not in path.relative_to(paths["output"]).parts:
            h.stage_output(run,"solo",path)
    lock = h.lock_answers(run,["solo"])
    require(lock["state"]=="LOCKED" and h.isolation_report(run)["status"]=="PASS","lock failed")
    print("LOCKED",run/"answer-lock.json")


def evaluate(bot,run,corpus,label):
    h = load(bot)
    require(label in ("7","8"),"Expected evaluator appendix 7 or 8")
    original, = corpus.glob(f"Appendix-{label}-Solutions-*.md")
    result = h.prepare_evaluator_inputs(run,corpus,[original])
    print(result["state"],run/"evaluator-inputs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="phase",required=True)
    start = sub.add_parser("answer")
    start.add_argument("--question",type=Path,required=True)
    start.add_argument("--source",action="append",required=True)
    start.add_argument("command",nargs=argparse.REMAINDER)
    finish = sub.add_parser("evaluate")
    finish.add_argument("--appendix",choices=("7","8"),required=True)
    for part in (start,finish):
        part.add_argument("--run",type=Path,required=True)
    args = parser.parse_args()
    bot = ROOT/"KnowledgeBase"/BOTS["CLI35"]
    if args.phase=="answer":
        command = args.command[1:] if args.command[:1]==["--"] else args.command
        answer(bot,args.run,args.question,args.source,command)
    else:
        evaluate(bot,args.run,ROOT/"KnowledgeBase"/NAMES["CLI35"],args.appendix)


if __name__=="__main__":
    main()
