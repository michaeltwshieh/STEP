# Routing Core - International Taxation, AML and Compliance

Run this algorithm for every MCQ, prose sub-part and drafting sub-part before using
`section-a.md` or `section-b.md`. It is workflow only. `Content.md` is the sole map
of legal sources.

## 1. Input and mode

Transcribe the full question, every option, facts, marks, command word, polarity,
attachments and requested deliverables. Namespace them as `exam_question:*`,
`exam_attachment:*`, `course_manual:*` or `course_appendix:*`. An exam Appendix 2
is never course Appendix 2. Split each item into independent answer units and set mode
to exactly `MCQ`, `PROSE` or `DRAFTING`.

For every unit create the pre-answer RoutePlan before opening substantive files. Record
the eight classification arrays required by the schema, facts, claims, entities,
candidate routes, relationship sets, source access, gaps and final trace. Reserve MCQ
selection and closest options until option analysis is complete.

## 2. Course-specific classification

`jurisdiction_factors` records residence, domicile, source, situs, incorporation,
management and control, forum, regulator, FIU and reporting jurisdiction. `trust_architecture`
records the entity or arrangement only where a trust, company, partnership or foundation
affects the tax or compliance route. `actor_capacities` records taxpayer, settlor,
trustee, beneficiary, company, partnership, foundation, financial institution, NFE,
account holder, controlling person, customer, regulator and service provider.
`power_characteristics` distinguishes CDD, monitoring, SAR, disclosure, reporting,
confidentiality, privilege, supervision, sanctions control and enforcement obligations.
`relationships` records customer-provider, taxpayer-state, trustee-beneficiary,
reporting-financial-institution, controlling-person-account and regulator-provider
relationships. `lifecycle_stages` runs from onboarding and classification through
monitoring, filing, investigation, enforcement and review. `governing_instruments`
records legislation, treaty, course guidance, trust/company instrument, policy, form
and report. `standing` records who must identify, report, consent, disclose, inspect,
challenge, enforce or receive information.

Do not infer reportability, criminal knowledge, tax residence, beneficial ownership,
controlling-person status or a sanctions hit from a title. A person can be a beneficiary
without being a controlling person. A financial institution, NFE, account and reportable
account are distinct classifications.

## 3. Fact and claim ledger

Record every material fact and every MCQ option claim. Each row has a source need and
one disposition: `used - outcome`, `used - content`, `supported`, `refuted`, `partly
true but not best`, `condition`, `not outcome-changing`, `input gap`, `materials gap`,
or `materials do not resolve`. MCQ options and option claims must be one-to-one. No
fact or claim may be orphaned.

## 4. Additive routing and second pass

Read the quick map, module outlines, appendix registry and syllabus references. Union
routes triggered by every option, fact, relationship, requested document and plausible
interpretation. Do a second pass independently, listing each relationship and each
stage. Include a route only when it supplies a unique rule, authority, procedure,
classification, deadline, calculation, document component or consequence. Route FATCA
and CRS separately, including entity classification, due diligence, account status,
controlling person, report and exception. Route sanctions by date and jurisdiction.

## 5. Relationship sets and relevance gate

Use `XOR` for mutually exclusive entity classifications, jurisdictions, tax tests or
reporting regimes, `AND prerequisite` for each required CDD, classification, consent,
report, authority or record, `SEQUENCE` for onboarding, monitoring, filing and review,
and `OPTIONAL overlay` for a treaty, exchange agreement, court order, privilege,
sanctions exception or local registration activated by supplied facts. Keep alternatives
isolated. The hard relevance gate asks what fact triggers a route, what unique
contribution it makes, what answer letter, sentence, confidence, calculation or
document part changes, and whether it fits the classifications and marks. Default to
discard.

## 6. Exact verification and document chain

Open the exact heading, clause, footnote or appendix passage. Record filename,
heading, PDF page position, actor, condition, exception and stage. A footnote citation
does not prove reproduced wording. For a form or report reconcile the responsible
actor, upstream authority, reporting period, data fields, attachments, signature,
submission, records and filing. Do not invent a threshold, tax rate, return, schedule,
form or regulator deadline.

## 7. Gaps, allowlist and validation

Freeze the pre-open allowlist and hash, then add every actual open with namespace,
role and SHA-256. A forbidden source remains forbidden even if called a check source.
State missing or conflicting materials as a `materials gap`, preserve conditional
branches and do not replace the gap with current web law. Validate the finished plan
with the local validator. Exit 0 and `VALID` establish structural validity only. The
render decision controls output: `render`, `render_with_placeholders` with explicit
gaps, or `do_not_render` with no substantive answer. Retain plan ID, canonical hash
and report reference only in the private check trace.

The Routing v2 candidate has a recorded NO-GO after critical blind-suite failures.
Structural tests are not evidence of activation or exam accuracy.

## Implementation contract

Set `schema_version` to `route-plan-v2` and `exam_code` to `CLI35`. A question without a supplied jurisdiction uses `genuinely_unknown`, with the uncertainty made explicit. For an unused classification state why it does not apply. Keep paths relative to the working source root. Register manual modules and the single `Syllabus.md` under `course_manual`. Use `course_appendix` for appendix files. Check embedded transcriptions and page references before using numerical results. Include requested workings in the assessed answer. A reporting obligation in one jurisdiction does not automatically displace another. Apply XOR only where the source establishes mutual exclusivity.

## Answer sources

Only Appendices 1–6 are answer sources. Appendices 7 and 8, the self-assessment key and their original or converted containers are excluded even for comparison. A declared RoutePlan does not monitor direct reads. Use the separate evaluator only after answer locking.
