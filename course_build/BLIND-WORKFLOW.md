# Controlled practice and marking for CLI34 and CLI35

Use a fresh local answer process for each attempt. An ordinary Codex workspace is suitable for practice. It can still reach other files or previous conversations. Discard any attempt already exposed to a solution.

## What the checks establish

The operator in [blind.py](blind.py) verifies the chosen answer package, prepares a private input tree, runs a local command under the macOS sandbox, stages the outputs and locks their hashes. The operator supplies the question, selected source files and command. No model, marking service or Codex session is launched automatically.

Only the command and its sandboxed descendants receive this filesystem policy. It allows the prepared files, output directory and selected system resources, including disk-space metadata. File metadata is visible more broadly. The log check looks for denials associated with the launched process ID over the command's duration. It cannot certify every descendant's activity.

The manifest records the files the operator made available to the process. It cannot tell which passages the model read. The RoutePlan records the answerer's declared uses. A successful lock checks the recorded command result and staged bytes. It does not establish that the answerer followed the routing instructions, ran validation, wrote a complete answer or earned marks. A trusted operator must verify those points separately.

## Prepare an attempt

1. Start in the repository root on macOS.
2. Create a reviewed, question-only UTF-8 text or Markdown file without personal details, hints or solutions.
3. Select the course and permitted sources from its Content.md. Use only registered module, appendix or syllabus basenames. Repeat `--source` to supply more files.
4. Choose a new private run directory outside the repository.

```sh
QUESTION="/absolute/path/to/question.txt"
RUN="$(mktemp -d)/run"
COURSE="CLI35"
SOURCE="Course-Manual-Module-06-Principles-of-International-Tax-Law-III-Compulsory.md"
```

For Trustees’ Duties, set `COURSE="CLI34"` and select a matching source such as `SOURCE="Course-Manual-Module-02-Asset-allocation.md"`. Trustees’ Duties Appendices 7 and 8 are instructional. Taxation Appendices 7 and 8 are excluded worked solutions. Both packages exclude the manual answer keys.

5. Launch a compatible, trusted local answer program. Replace the executable below with the program's actual path. Keep all evaluator information out of its arguments and context.

```sh
.venv/bin/python -B -m course_build.blind answer \
  --course "$COURSE" --run "$RUN" --question "$QUESTION" --source "$SOURCE" \
  -- /absolute/path/to/compatible-local-answer-program
```

CLI35 is the default for older command lines. Run directories from the earlier harness lack the course identity needed for release. Use a fresh run with the current harness.

## Inside the answer process

The working directory contains `question/`, `workflow/` and `course/`. The operator supplies eight workflow Markdown files, including README.md and submission-checklist.md, plus the validator and its schema. The checklist is workflow guidance only. `ROUTING_MANIFEST` lists the declared inputs and their hashes. The source root `course/` contains SOURCE-MANIFEST.json, the chosen sources at their registered basenames and a byte-identical mirror of the question under `question/`. Use the relative path `question/<filename>` for the exam question in the plan. Use the plain registered basenames for course sources.

1. Follow the workflow files and freeze the proposed source list before reading substantive passages.
2. Save each plan under `ROUTING_OUTPUT_ROOT` with a separate filename for each answer unit.
3. Run the validator inside the answer process before rendering. This example uses the Command Line Tools interpreter where installed.

```sh
/Library/Developer/CommandLineTools/usr/bin/python3 -I -B \
  workflow/routing-v2/scripts/validate_route_plan.py "$ROUTING_OUTPUT_ROOT/plan.json" \
  --source-root "$ROUTING_INPUT_ROOT/course" --output "$ROUTING_OUTPUT_ROOT/report.json"
```

4. Require exit code zero, a VALID report and a render decision that permits the proposed output. Disclose unresolved placeholders. A do_not_render decision permits no substantive answer.
5. Write the answer to standard output or a separate file under `ROUTING_OUTPUT_ROOT`. The harness reserves `answer.stdout` and `answer.stderr`. Keep temporary files under `TMPDIR`. Files in directories named `tmp` are excluded from the lock.

## Mark separately

1. Require a successful process exit and the LOCKED message.
2. Verify that the answer, plan and matching validation report for every unit are complete in `$RUN/answer-outputs/solo/`. Stop after a denial, failed audit, incomplete answer or missing report.
3. End the answer session.
4. In a separate evaluator process, set `MARKING` to the folder containing the approved marking material. Keep it outside the answer packages and the run directory.

For **either course with an independent rubric**, use the same `COURSE` and `RUN` as the locked attempt. Supply each marking file by its basename. Repeat `--evaluation-file` for additional files.

```sh
MARKING="/absolute/path/to/separate/marking-folder"
.venv/bin/python -B -m course_build.blind evaluate \
  --course "$COURSE" --run "$RUN" --marking-dir "$MARKING" --evaluation-file rubric.md
```

For a **CLI35 FATCA or CRS case study**, select one approved split file from that separate folder. Use `--appendix 7` for FATCA (`Appendix-7-Solutions-*.md`) or `--appendix 8` for CRS (`Appendix-8-Solutions-*.md`). The selected pattern must match exactly one file.

```sh
MARKING="/absolute/path/to/separate/marking-folder"
.venv/bin/python -B -m course_build.blind evaluate \
  --course CLI35 --run "$RUN" --marking-dir "$MARKING" --appendix 7
```

For an existing **complete** CLI35 split archive, the older `evaluate --run "$RUN" --appendix 7` or `8` command still works. Without `--marking-dir`, it looks under `KnowledgeBase/<full CLI35 course name>/` as specified in [sources.py](sources.py). Leave that location absent unless the entire archive is present. A single file there causes a fresh package check to fail.

5. Require `EVALUATOR_READY_AFTER_LOCK` and the manifest in `$RUN/evaluator-inputs/` before scoring. Check that the course, question and rubric match. If a file is missing or copying fails, correct the marking inputs and retry against the same lock. A successful release cannot be repeated for that run.
6. Mark the locked answer against the matching rubric in `$RUN/evaluator-inputs/`. Neither command awards marks.
7. Record the question set, marks available and awarded, omissions, unsupported claims and calculation errors. Keep the examiner independent of the answer session. Never return the marking files to the answering process.

For an accuracy study, decide the marking rules and holdout questions before the first attempt. A hand-picked source list gives routing clues. Label such runs as assisted retrieval and test unaided source selection separately. Keep failed or incomplete attempts in the results and report how they were treated. Never infer an exam pass rate from these checks.

## Reproducible local checks

```sh
.venv/bin/python -B -m unittest course_build.tests.test_blind -v
```

The tests use the answer-only distributions, synthetic questions and disposable marking files. On macOS they exercise both sandboxed validators, a permitted read, an undeclared-file denial and post-lock evaluator release. They do not exercise an AI answerer or change the Routing v2 NO-GO finding.
