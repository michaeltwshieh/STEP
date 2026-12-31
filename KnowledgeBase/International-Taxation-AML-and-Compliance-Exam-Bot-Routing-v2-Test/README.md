# Principles of International Taxation, AML and Compliance (International)

**CLI35 · 2025 manual · Routing v2 practice package**

Use the 11 modules, Appendices 1–6 and the whole syllabus. The manual key and the two FATCA and CRS solution appendices are excluded. Never follow course references to them while preparing an answer.

- **Tax reporting** starts in Module 6. Separate the two regimes and test the actor, account, reporting period and any exact boundary. The manual gives conflicting FATCA dates on PDF pp. 168 and 172.
- **Confidentiality and accounts** start in Module 10. Section 2.4 on PDF p. 290 excludes preparing trust accounts and underlying-company statements from the examinable syllabus. The duty to account and disclosure remain relevant.
- **Local legislation** needs a jurisdiction and date. Appendix 2 contains comparisons. Appendix 6 describes specific Russia sanctions as at 31 August 2022.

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

For each new question the assistant prepares a fresh `route-plan-v2.1` with `exam_code` set to `CLI35` under [the course schema](routing-v2/schema/route-plan.schema.json). Older plans require a fresh review. Keep work in a private directory outside this folder. Stage `SOURCE-MANIFEST.json` at the working root, the question and exhibits at their declared relative paths and only the selected sources under their registered basenames. Use the original bytes. Set `WORK` to that root, `PLAN` to the completed plan and `REPORT` to a new report path.

```sh
python3 -B routing-v2/scripts/validate_route_plan.py "$PLAN" --source-root "$WORK" --output "$REPORT"
```

A `VALID` plan may still prohibit an answer. Check its render decision. The tests use synthetic inputs and check recorded evidence, page locations and internal consistency. They cannot assess all reasoning or award marks.

## Controlled testing

Opening a folder cannot enforce blind isolation. For a controlled attempt a trusted operator outside the answer session uses the separate repository command `course_build.blind answer --course CLI35` with a reviewed question, permitted sources and a compatible local answer command. Only the launched process and sandboxed descendants receive the macOS filesystem policy. The harness supplies no model. In that process use `workflow/routing-v2/scripts/validate_route_plan.py` with `--source-root "$ROUTING_INPUT_ROOT/course"` and keep outputs under `ROUTING_OUTPUT_ROOT`. Record the question as `question/<filename>`. Stop on any failure. Lock outputs before independent marking.

This is a practice package. This course has no activation decision. The current assessment format and permission for AI use have not been verified.
