# STEP Advanced Certificate in Trustees' Duties - Investment and Management of the Trust Fund

**Routing v2 test package · CLI34 · 2025 manual**. Open this directory alone for ordinary practice. A direct workspace session is not a filesystem sandbox.

1. Read `AGENTS.md` and `CLAUDE.md`.
2. Supply one complete question, including marks, options and any attachments.
3. Use `Content.md` to select sources before reading passages.
4. Apply `routing-core.md` and the relevant Section A or B instructions.

## Sources

The package contains 12 modules, 24 appendix documents, one whole syllabus and embedded formula and table transcriptions. The introduction is the first chapter in the Module 1 file.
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

`PLAN` and `REPORT` are the paths for the JSON plan and validation result. `WORK` is the working directory. The plan must specify `exam_code` as `CLI34`. Use `routing-v2/schema/route-plan.schema.json` for the exact fields. The test fixture demonstrates the structure. Do not use a test plan as an answer.

## Limits

The original Company Law V2 candidate received a **NO-GO** after critical errors in blind testing. This independent adaptation has no activation decision. Structural checks cannot establish correct issue selection, accurate calculations or examiner marks. Confirm the assessment rules and any permitted assistance independently.
