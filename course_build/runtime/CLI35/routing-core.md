# CLI35 · Routing v2 for International Taxation, AML and Compliance

This is a procedure. Only the opened question and exhibits establish case facts.
Only the relevant opened course passages support course propositions. Keep a
short evidence record with verifiable findings, computations and source locations.
Do not write a narrative of private deliberation.

## 1. Define the answer unit

1. Preserve the question number, labels, shared facts, exact verbs, polarity,
   dates, figures, units, limits, option text, referenced exhibits and deliverables.
   Capture each material qualification, including negatives and exceptions.
2. Split independently answerable parts by output. Keep linked workings and
   interpretation together. An MCQ about a document stays `MCQ`. Use `PROSE`
   for explanations, advice, comparisons and standalone calculations. Use
   `DRAFTING` only to produce the requested instrument, form or operational
   document. Do not draft a document merely because it is mentioned.
3. Carry shared facts into each dependent unit. Link later calculations to the
   original inputs and checked unrounded results. Do not import a conclusion
   from a different scenario. Keep alternatives separate.
4. Use the stated marks or `null` when absent. Do not divide a shared total
   arbitrarily. Missing marks alone do not prevent an answer. If the question
   itself is cut off or an essential exhibit is missing, ask for the specific
   missing item. Never invent missing options, figures or a user instruction.

Start a fresh plan before course retrieval using `routing-v2/schema/route-plan.schema.json`,
`schema_version` = `route-plan-v2.1` and `exam_code` = `CLI35`. Always work
from this course’s current schema. Never reuse a completed plan or its verdict.
Give facts, claims, calculations, routes, relationship sets and document fields
distinct IDs. Use `case_refs` only for cases that matter to the question.

Set `answer_unit.calculation_required` explicitly. Use `true` for arithmetic
inside any mode, including a numerical MCQ or a calculated clause. Use `false`
for qualitative comparisons. For non-MCQs leave `polarity` and
`selected_option` null, `mcq_options` and `closest_options` empty, and omit
`target_verdict`. Leave conclusions open until verified.

## 2. Capture facts and classify the problem

Give each material fact a disposition and locate it in the question or exhibit.
Preserve signs, units, qualifiers and exact amounts. Use `subject_id` for a
recorded entity or `null`. Use `entities: []` when there are no relevant actors
or assets. When a role is known but legal form is unstated, select entity type
`unspecified`. Do not guess a legal form. Support each precise count with a
`cardinality` fact for the same entity, count and kind.

Omit inapplicable classifications. Only include a non-empty list for a dimension
that affects this question. Use `supplied` with deciding facts or
`choice_delegated` for an express choice. Mark a relevant unresolved issue
`genuinely_unknown` with `value: null`. A missing detail matters only where it
can change the answer.

- `entity_and_account_status` covers each entity, account, holder, controlling
  person and financial institution classification. Use separate records for
  the arrangement and its provider. A non-reporting financial institution
  remains distinct from a non-financial entity.
- `applicable_regimes` and `obligations_and_exceptions` separate each tax,
  AML, confidentiality, regulatory or reporting test, duty and exception.
- `tax_basis_and_period` captures the tax base, relevant period and any relief.
- Use `jurisdiction_factors`, `actor_capacities`, `relationships` and
  `lifecycle_stages` for relevant connections, responsibilities and timing.
  Never assume an entity, trust or governing jurisdiction on a general question.

## 3. Choose sources before opening course passages

1. Use the module owner, issue routes, section outline and appendix registry
   in `Content.md`. Form a candidate set from each fact, option, requested
   deliverable and plausible alternative.
2. Check relationships and stages independently for missing conditions,
   exceptions, authority, consequences, numerical conventions or document parts.
   Keep a second source only if it could change a claim, result, drafting
   component or confidence. A second pass does not require a second file.
3. Prepare the working directory described in `README.md`. Keep the manifest
   and original relative filenames. Register the question under `exam_question`,
   supplied exhibits under `exam_attachment`, modules and `Syllabus.md` under
   `course_manual` and course appendices under `course_appendix`. An exam
   appendix stays an exhibit regardless of its number. Workflow files are
   never answer evidence. Course Appendices 7 and 8 and all answer keys
   are excluded, including for comparison. If an exam exhibit has the same
   label as an excluded appendix, first verify it is part of the supplied
   question. Stage its unchanged bytes as `exhibits/exam-7.md` or an analogous
   unambiguous name and retain the original label in the facts. Never rename
   or stage excluded material. If provenance is unclear, stop that unit.
4. Freeze `source_access.allowlist` before substantive access. Use one
   entry per namespace/path with its intended role. Set `allowlist_frozen`
   to `true`. Compute `allowlist_sha256` from the UTF-8 bytes of Python
   `json.dumps(allowlist, sort_keys=True, separators=(",", ":"))` using SHA-256.
5. Open only the declared inputs. Record each distinct file once in `actual_open`
   with matching role, namespace, path and SHA-256 of its real bytes. Reconcile
   both lists exactly. If a new file or different role becomes necessary, stop
   that plan and start a fresh one with the revised scope. Never retrofit a
   freeze, invent a read or erase an unauthorised access.

## 4. Verify propositions and reconcile routes

Read the governing passage in context, including conditions, exceptions, table
headers, adjoining pages and relevant `## Footnotes`. Confirm the date, actor,
applicable regime, authority and stage. A reference to a case or outside text
does not establish its full contents. Prefer the specific applicable rule to a
general summary only after checking scope. If a real conflict remains, identify
both passages and what turns on it. Never silently repair a source from memory.

- Include the actual question as a mandatory incorporated route. Incorporate
  relevant exhibits. For course evidence give `source.pinpoint` as a precise
  heading or short exact excerpt. Give each incorporated passage its
  one-based `pdf_page` within that volume. If several pages matter, record
  separate routes for them under the same file entry. An editorial check
  is a prompt to read the passage. It cannot support a claim on its own.
- Use `mandatory` with `incorporated` and a supporting trigger fact for each
  contribution used. Use `optional` with `conditional` for unresolved branches
  or `checked_not_relevant` for a passage actually checked and discarded.
  File roles follow the strongest passage used, with `incorporated` first,
  then `conditional`, then `check_only`. A `forbidden` file never enters the
  allowlist. Distinguish requested outputs from companions and background checks.
- Use `XOR` only for genuinely exclusive choices, `AND prerequisite` for all
  required routes, `SEQUENCE` for ordered steps and `OPTIONAL overlay` for an
  additional route activated by the facts. Match membership both ways. Selected
  sets need supporting facts. An exclusive route rejected in one set cannot
  be selected elsewhere. An unresolved set selects nothing. Link a gap to
  that set or an affected route. Only use `conditional` with `unresolved: true`
  and matching `gap_ids`. A discarded alternative is `checked_not_relevant` if read.
- Give every claim one disposition. Use `answer_assertion` or `document_assertion`
  with `option: null` outside MCQs. Link each resolved claim via `route_ids`
  to an incorporated module or appendix passage supporting the requested
  output or a necessary companion. Reference only incorporated routes. A
  question, syllabus, map or background check alone cannot prove a claim.
- Give **every** route exactly one `final_trace` entry. Copy `unique_contribution`
  verbatim into `contribution` and specify the intended `answer_location` or
  exclusion. Omit `requested_document_chain` for analysis and MCQs. For a
  requested operational document use the fields in `section-b.md`.

## 5. Check numerical work

For each required calculation enter a `calculations` row with `id`, supporting
`route_ids`, `inputs`, `formula`, `substitution`, `units`, `rounding`, `result`
and `independent_check`. Use the same evidence rules as for claims. Write all
these fields as strings except the list of route IDs. For an unstated convention
verify the matching course method. Preserve precision to the final step.
Recalculate separately using a reverse calculation, component totals, an
alternative expression or a boundary check. Resolve any discrepancy before
selecting or presenting a result.

For a supported partial calculation whose result cannot be settled,
set `unresolved: true` and `gap_ids` on its row. Identify that row under
`affected_ids` in the matching gap. Explain what is missing and never present
a placeholder as a completed calculation.

Check the original transcribed row, column, sign and denominator. Never force
a result to match the nearest option. Show requested workings in the answer.

Check the precise base, period, currency, rate, threshold boundary, exemptions
and any relief before applying a tax or reporting test. For deadlines verify
the start event and calendar convention. For risk scores use only the supplied
or verified scale. Quoting a threshold alone is not a calculation.

## 6. Decide whether the unit can be answered

Record `render_authorization`. Keep `render_gate` exactly
`{"status":"not_rendered","validation_report":null}` in the pre-answer plan.

If the question promised an exhibit but it is missing or unreadable, treat
that as missing input. If a complete exercise refers to a source outside
this package without supplying it, record a materials gap for any conclusion
that needs the source. If the task asks only whether this package contains a
particular clause, answer that narrow question from the available evidence.
Do not reconstruct the absent wording.

- **Missing input.** A missing essential fact, option or unreadable exhibit
  gets an `input gap` fact, `input_complete: false` and `do_not_render`.
  Request only the blocking input. A fully supplied hypothetical deliberately
  testing alternatives may be answered conditionally on its stated terms.
- **Complete and supported.** Use `input_complete: true`, `answerable` and
  `render` only when no unresolved gap or placeholder remains.
- **Qualified MCQ.** Only the narrow `practice_choice` exception in
  `section-a.md` permits a letter with one unresolved option conclusion.
  Preserve the literal rule and disclose the qualification. A complete
  question with a genuine tie or no course support stays blocked.
- **Bounded gap.** With complete input and a useful supported partial answer,
  record `materials_gaps` with descriptions, affected IDs and `conditional`
  or `placeholder` resolution. Put all affected fact, claim, route and
  component IDs in `affected_ids`. Link unresolved routes and document parts
  back via `gap_ids`. Unresolved routes stay conditional.
  Use `render_with_placeholders` and `conditional answer`, `partial course coverage`
  or `answerable with placeholders`. State each condition or blank where it
  matters in the answer, even in a shortened response.
- **No supported outcome.** If the course cannot resolve the decisive point,
  use `materials do not resolve` and `do_not_render`. Give only the precise
  gap and a useful verification step for that unit. Never guess a letter.

## 7. Validate before answering

Use fresh private `PLAN` and `REPORT` paths outside the package. Set `WORK`
to the staged source root in `README.md`. Run from this package.

```sh
python3 -B routing-v2/scripts/validate_route_plan.py "$PLAN" --source-root "$WORK" --output "$REPORT"
```

Require exit 0 and `VALID` for this exact plan, then enforce its decision.
Check the report's plan ID, hash and authorisation. Keep validation metadata
in the working record. If the tool fails, correct the underlying issue and
rerun before rendering. If validation remains unavailable, identify the block
without a substantive answer or a claimed pass. Revalidate any changed plan.
A valid plan cannot establish that the chosen passage supports the claim,
that arithmetic is correct or that the answer would earn marks.
