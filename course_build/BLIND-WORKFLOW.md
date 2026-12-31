# Local blind-answer workflow for International Taxation

**Use a fresh, isolated answer process.** Opening the bot folder in Codex is suitable for ordinary practice. Choosing a workspace does not revoke filesystem permissions. A direct session may still reach sibling files, PDFs, combined Markdown, prior answers, tools and conversation history. A session already exposed to the solutions cannot become blind retrospectively.

## Where access is controlled

The answer package contains Appendices 1–6. Appendix 7 contains the FATCA solutions and Appendix 8 contains the CRS solutions. Their original Markdown files remain in the separate full corpus. The package builder excludes the solutions and answer key at the source-page boundaries. The original exercise prompts sometimes mention where answers are published.

The manifest checks integrity and the RoutePlan validator checks declared access. Neither intercepts filesystem reads. The trusted operator uses [blind.py](blind.py) to check the package, prepare the selected inputs, launch a **child command** under a local macOS Seatbelt policy, stage its outputs and lock their hashes. Only the launched process and its sandboxed descendants receive that policy. They can read the opened inputs, their own output and required OS resources. File metadata is visible more broadly. This is not a sandbox for the Codex desktop app or its tools. The harness cannot establish that a question or command is free of clues.

The trusted operator retains access to the corpus. The evaluator command checks the lock, the failure log and output hashes before copying the requested solution into a separate evaluator tree. File hashes detect changes under this trusted-operator model. They cannot protect the run against a privileged operator altering both the artefacts and the records.

## Controlled run

1. Start in the repository root on macOS with a clean process. Keep previous conversations and answer keys out of the answer context.
2. Prepare a local, question-only .txt or .md file with no personal data, hints or worked answers.
3. Choose the minimum relevant source basenames using the bot’s Content.md. The example below uses Module 6. Repeat the --source argument for each additional approved source.
4. Set the paths in the operator shell. Choose a private location outside the repository. The final run directory must not exist.

```sh
QUESTION="/absolute/path/to/question.txt"
RUN="$(mktemp -d)/run"
SOURCE="Course-Manual-Module-06-Principles-of-International-Tax-Law-III-Compulsory.md"
```

5. Run a trusted local answer command in the harness. Replace the example executable with the real program. It must run within the profile, read the question and selected sources from the declared directories, and return its answer on standard output or in ROUTING_OUTPUT_ROOT. The operator supplies the command directly without a shell expansion of answer material.

```sh
.venv/bin/python -B -m course_build.blind answer \
  --run "$RUN" --question "$QUESTION" --source "$SOURCE" \
  -- /absolute/path/to/compatible-local-answer-program
```

The working directory contains question/, workflow/ and course/. ROUTING_MANIFEST lists the declared paths and SHA-256 values. The six workflow Markdown files are supplied automatically. The operator does not include a model or install an answer program. This command does not start Codex. If a compatible process is unavailable, use ordinary practice or a separately verified isolated environment that cannot reach the corpus. Do not represent a direct session as a controlled run.

6. Require a successful exit and the LOCKED message. The output directory is `$RUN/answer-outputs/solo/`. Check that the answer is complete. A successful process or a nonempty output alone cannot establish answer quality. Stop after any denial, audit failure or incomplete run. Start a new run if needed.
7. End the answer phase before starting a separate evaluator. For FATCA use 7, or use 8 for CRS. Choose one per fresh run.

```sh
.venv/bin/python -B -m course_build.blind evaluate --run "$RUN" --appendix 7
```

8. Review the locked answer and matching evaluator material only in `$RUN/evaluator-inputs/`. Never feed evaluator material back into an answer session. The evaluator command prepares files and does not score answers.

## Reproducible local check

```sh
.venv/bin/python -B -m unittest course_build.tests.test_blind -v
```

This uses a temporary synthetic question, the local /bin/cat command, an outside sentinel and the actual macOS sandbox. It verifies denial before locking, a permitted read, refusal of an undeclared file, rejection of renamed key copies, answer staging and evaluator release after locking. It does not exercise an AI model, prove the quality of a response or change the original Routing v2 NO-GO finding.
