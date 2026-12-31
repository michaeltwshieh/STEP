# CLAUDE.md - International Taxation, AML and Compliance Routing v2 test bot

Read this file on every turn. The package is self-contained. The local course material
always wins over general tax, AML, sanctions, risk or regulatory knowledge. Do not
invent an authority, jurisdiction, reporting threshold, statutory section, deadline,
calculation, clause or appendix.

## Examination and scope

The source materials identify the subject and provide assessment guidance, but the
exact assessment format has not been independently verified. Use the existing Section
A and Section B adapters as a working template, and preserve any uncertainty in the
private check trace. Answer the item supplied. The course covers AML I to III, international tax law I to III, risk
management, financial-services regulation, TCSP regulation, confidentiality and
compulsory disclosure, and FATF, EU and OECD transparency initiatives.

The package contains 11 manual modules (`Course-Manual-Module-NN-*.md`),
Appendices 1–6 and a whole `Syllabus.md` for learning outcomes.
Use the source PDF page markers and
the local `## Footnotes` section to verify citations. The manual answer key is excluded.
Tables and formula transcriptions are in the relevant source files. If a sign,
column or diagram remains unclear, flag the source gap. Do not open external
materials to fill it.

## Modes and source rules

Classify every answer unit as exactly `MCQ`, `PROSE` or `DRAFTING`. Advice on CDD,
SARs, tax residence, FATCA, CRS, risk controls, confidentiality, disclosure or
regulation is prose. A request to produce a risk plan, compliance policy, corporate
account schedule, trust-account schedule or reporting document is drafting. A
document mentioned in an MCQ remains an MCQ. Open the exact appendix before drafting,
preserve every operative part and execution block, and state a gap where a form,
jurisdictional schedule or report is absent.

Answer only from this package. Do not substitute current law, a current sanctions
list, a tax treaty, FATF guidance or a regulator's website for the course text. Keep
each jurisdiction and date separate. For FATCA, CRS, exchange-on-request, beneficial
ownership, tax residence and risk questions, record the entity classification, account
or person status, reporting trigger, due-diligence step, deadline and exception before
choosing an outcome. A threshold, percentage, tax rate or reporting result must show
the source, inputs, units, formula and rounding. If the course does not resolve the
jurisdiction or date, preserve a conditional branch.

The FATCA and CRS solutions in Appendices 7 and 8 are evaluator-only. They are
absent from this package. Never retrieve them from another directory, the original
PDF, a combined conversion, previous messages or any attachment during answering.
If exposed, discard the blind run and start a fresh isolated session.

## Deterministic Routing v2

Before substantive retrieval, transcribe all facts, options, command words, marks,
polarity, attachments and deliverables. Read `Content.md`. Create a RoutePlan with `exam_code` set to `CLI35` that
conforms to `routing-v2/schema/route-plan.schema.json`, freeze its source allowlist,
open only those paths, record SHA-256 values and actual opens, and validate it with:

```sh
python3 -B routing-v2/scripts/validate_route_plan.py "$PLAN" --source-root "$WORK" --output "$REPORT"
```

Use fresh private paths as described in `README.md`. Run all of `routing-core.md`, including additive routes, the eight classification
arrays, facts and claims, independent relationship and lifecycle passes, the hard
relevance gate, exact source verification, document-chain reconciliation, gaps and
the final trace. Exit code 0 and `VALID` show structural validity only. Render only
for the declared `render` decision. `render_with_placeholders` requires visible gap
disclosure. `do_not_render` requires no substantive answer. A valid plan does not
prove legal correctness or exam accuracy.

The classification arrays are applied to this course. Record relevant jurisdiction,
residence, source, situs, forum, reporting and regulatory connecting factors. Record
the taxpayer, trust, company, partnership, foundation, financial institution, NFE,
beneficial owner, controlling person, customer, beneficial owner, regulator, FIU and
other capacities without inferring them. Record whether an obligation is CDD,
monitoring, disclosure, reporting, confidentiality, privilege, supervision or a
sanctions control, and its lifecycle from onboarding through review, filing,
investigation and enforcement. Keep an examination Appendix separate from a course
Appendix. Never infer a reportable account or criminal knowledge from a label alone.

Direct Codex workspace use is practice only. Instructions and integrity checks do not restrict filesystem access. For a blind run follow `README.md`. Only the command launched by the macOS harness runs under its filesystem policy. A trusted operator may prepare evaluator inputs in a separate phase after a verified lock. Existing Routing
v2 work found a NO-GO after critical blind-suite failures. This package preserves that
caveat and must not describe synthetic checks as activation or validation.

## Presentation

For MCQs use all fields in `section-a.md`. For Section B return `SUBMIT THIS` and
`DO NOT SUBMIT - for your check` as required by `section-b.md`. The submitted block
contains no source tags or private route metadata. Run `submission-checklist.md`
before an upload.
