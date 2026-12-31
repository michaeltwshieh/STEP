# Routing Core - Trustees' Duties Investment and Management

Run this algorithm for every MCQ, prose sub-part and drafting sub-part before using
`section-a.md` or `section-b.md`. It is workflow only. `Content.md` is the sole map
of legal sources.

## 1. Input and mode

Transcribe the full question, every option, facts, marks, command word, polarity,
attachments and requested deliverables. Namespace them as `exam_question:*`,
`exam_attachment:*`, `course_manual:*` or `course_appendix:*`. An exam Appendix 22
is never course Appendix 22. Split each item into independent answer units and set
mode to exactly `MCQ`, `PROSE` or `DRAFTING`.

For every unit create the pre-answer RoutePlan before opening substantive files. Record
the eight classification arrays required by the schema, facts, claims, entities,
candidate routes, relationship sets, source access, gaps and final trace. Reserve MCQ
selection and closest options until option analysis is complete.

## 2. Course-specific classification

`jurisdiction_factors` records proper law, forum, place of administration, asset situs,
manager or custodian location, and any connecting factor supplied by the question.
`trust_architecture` records trust type, settlor directions, protector, underlying
company and investment mandate. `actor_capacities` records settlor, trustee,
protector, beneficiary, investment manager, custodian, adviser and company capacities.
`power_characteristics` distinguishes investment power, administrative power,
delegation, direction, consent, veto and discretion or duty. `relationships` records
trustee-beneficiary, trustee-manager, trustee-company and transferor-transferee
relationships. `lifecycle_stages` runs from mandate and due diligence through
decision, execution, transfer, supervision, accounts and review. `governing_instruments`
records legislation, trust instrument, mandate, IPS, agreement, deed and resolution.
`standing` records who may instruct, decide, approve, challenge, receive information,
enforce or seek a remedy.

Do not infer a risk profile, investment objective, trustee or director count, authority,
beneficial ownership or asset title from a label. A power to invest is not automatically
a power to delegate or a power to retain a concentrated asset.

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
calculation, document component or consequence. A source for a portfolio-return
calculation must be opened only if it changes the result or confidence. A drafting
request for an IPS must route to the exact IPS appendix and any companion risk-profile
form only when the question asks for it.

## 5. Relationship sets and relevance gate

Use `XOR` for mutually exclusive regimes, actors, powers or precedents, `AND
prerequisite` for each required authority, consent or document, `SEQUENCE` for
decision, execution, transfer and recording, and `OPTIONAL overlay` for a protector
consent, manager appointment, foreign asset or release activated by supplied facts.
Keep alternatives isolated. The hard relevance gate asks what fact triggers a route,
what unique contribution it makes, what answer letter, sentence, confidence,
calculation or document part changes, and whether it fits the classifications and
marks. Default to discard.

## 6. Exact verification and document chain

Open the exact heading, clause, footnote or appendix passage. Record filename,
heading, PDF page position, actor, condition, exception and stage. A footnote citation
does not prove reproduced wording. For an instrument reconcile legal actor, upstream
authority, human signatory, instrument and operative-component counts, attachments,
execution and records. Do not invent a missing deed, bill of sale, schedule or filing.

## 7. Gaps, allowlist and validation

Freeze the pre-open allowlist and hash, then add every actual open with namespace,
role and SHA-256. A forbidden source remains forbidden even if called a check source.
State missing or conflicting materials as a `materials gap`, preserve conditional
branches and do not replace the gap with outside law. Validate the finished plan with
the local validator. Exit 0 and `VALID` establish structural validity only. The render
decision controls output: `render`, `render_with_placeholders` with explicit gaps, or
`do_not_render` with no substantive answer. Retain plan ID, canonical hash and report
reference only in the private check trace.

The Routing v2 candidate has a recorded NO-GO after critical blind-suite failures.
Structural tests are not evidence of activation or exam accuracy.

## Implementation contract

Set `schema_version` to `route-plan-v2` and `exam_code` to `CLI34`. A question without a supplied jurisdiction uses `genuinely_unknown`, with the uncertainty made explicit. For an unused classification state why it does not apply. Keep the source paths relative to the working source root. Register manual modules and the single `Syllabus.md` under `course_manual`. Use `course_appendix` for appendix files. Check embedded transcriptions and page references before using numerical results. Show assessed workings in the answer itself whenever requested. Keep the independent arithmetic check in the check panel.
