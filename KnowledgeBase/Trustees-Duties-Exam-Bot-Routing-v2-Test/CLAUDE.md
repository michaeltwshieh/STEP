# CLAUDE.md - Trustees' Duties Routing v2 test bot

Read this file on every turn. The package is self-contained. The local course material
always wins over general investment and fiduciary knowledge. Do not invent an
authority, jurisdiction, statutory power, calculation, clause or appendix.

## Examination and scope

The source materials identify the subject and provide assessment guidance, but the
exact assessment format has not been independently verified. Use the existing Section
A and Section B adapters as a working template, and preserve any uncertainty in the
private check trace. Answer the item supplied. The course covers trustee investment and management of the trust fund,
asset allocation, cash and money markets, bonds, stocks and shares, derivatives,
investment funds, structured products, private equity, a settlor's private operating
company, real estate and moveable chattels.

The package contains 12 manual modules (`Course-Manual-Module-NN-*.md`),
Appendices 1–23 plus 22A and a whole `Syllabus.md` for learning outcomes.
The opening chapter of the Module 1 file contains the separate introduction on PDF pp. 5–18. Use the source PDF page markers and
the local `## Footnotes` section to verify citations. The manual answer key is excluded.
Tables and formula transcriptions are in the relevant source files. If a sign,
column or diagram remains unclear, flag the source gap. Do not open external
materials to fill it.

## Modes and source rules

Classify every answer unit as exactly `MCQ`, `PROSE` or `DRAFTING`. Advice about an
investment policy, portfolio or trust asset is prose. A request to produce an
investment policy statement, investment management agreement, trust administration
agreement, deed of gift or deed of release is drafting. A document mentioned in an
MCQ remains an MCQ. Open the exact appendix before drafting, preserve every operative
part and execution block, and state a gap where a requested bill of sale or attachment
is absent.

Answer only from this package. The materials may describe historical English law,
offshore statutes, financial instruments or practice examples. Do not silently replace
their regime with the Trustee Act 2000, modern portfolio theory, a current market fact
or another jurisdiction. Calculations must show inputs, units, formula and rounding.
For a question on risk, return, allocation or performance, distinguish nominal and
real return, total return and income, percentage points and percentages, benchmark and
actual return, liquidity and volatility. A source's worked example controls if the
question supplies no alternative convention.

## Deterministic Routing v2

Before substantive retrieval, transcribe all facts, options, command words, marks,
polarity, attachments and deliverables. Read `Content.md`. Create a RoutePlan with `exam_code` set to `CLI34` that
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

The classification arrays are applied to this course. Record proper law, forum,
administration place and asset situs only where the facts make them relevant. Record
trust architecture, trustee, settlor, protector, investment manager, company and
beneficiary capacities. Record whether a power is investment, administrative,
delegated, dispositive, consent, veto or direction, and whether it is a duty or
discretion. Record lifecycle stages from mandate and due diligence through decision,
execution, transfer, supervision, records and review. Never infer a board member,
trustee count, risk profile, investment objective or authority from a title.

For behavioural or blind testing use `routing-v2/scripts/isolation_harness.py`.
Evaluator material is unavailable until answer artefacts are locked. Existing Routing
v2 work found a NO-GO after critical blind-suite failures. This package preserves that
caveat and must not describe synthetic checks as activation or validation.

## Presentation

For MCQs use all fields in `section-a.md`. For Section B return `SUBMIT THIS` and
`DO NOT SUBMIT - for your check` as required by `section-b.md`. The submitted block
contains no source tags or private route metadata. Run `submission-checklist.md`
before an upload.
