# Principles of International Taxation, AML and Compliance (International)

**CLI35 · 2025 manual · Routing v2 test package**

Open this folder alone for ordinary practice. Read `AGENTS.md` and `CLAUDE.md`, then select passages through `Content.md`. Use the individual modules, the syllabus and Appendices 1–6. The manual answer key and FATCA/CRS solutions are excluded. Course text can refer to excluded material. Do not follow those references during answering.

## Blind work

A direct Codex session can access anything its own tools permit, potentially including sibling directories. A folder, prompt, hash or RoutePlan cannot restrict those reads. Never claim a blind result from opening this folder. Start a fresh session without prior solutions.

For a controlled local run, a trusted operator uses the repository's `course_build.blind` command from outside the answer process. The operator checks the question, command and selected sources, then uses a fresh private run directory. Only the child process launched by `isolation_harness.py run-answer` runs under the macOS sandbox. It receives declared inputs under `question/`, `workflow/` and `course/`. Its output goes to standard output or `ROUTING_OUTPUT_ROOT`. The operator stages and locks every answer output before a separate evaluator process receives the matching solutions. Stop on any failure. Never pass evaluator text through arguments or the question. The harness does not launch an interactive Codex session or supply a model.

## Local checks

From this folder use Python 3.10 or later.

```sh
python3 -B routing-v2/scripts/check_package.py
python3 -B -m unittest discover -s routing-v2/tests -v
```

For a separate RoutePlan check, put the manifest, question and selected sources at their declared relative paths in a private working directory. Set `WORK` to that directory, `PLAN` to the plan JSON and `REPORT` to a new output path. Use `exam_code` CLI35.

```sh
python3 -B routing-v2/scripts/validate_route_plan.py "$PLAN" --source-root "$WORK" --output "$REPORT"
```

The earlier Company Law candidate received a **NO-GO** in blind testing. These checks do not establish correct reasoning, examiner marks, current assessment rules or permission to use AI.
