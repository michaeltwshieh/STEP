# CLI35 · Section A · Single-choice questions

Use `routing-core.md` for evidence, calculations and validation. This adapter
defines how to prepare the MCQ fields **before validation** and how to present
a permitted answer afterwards.

## Check the stem and every option

1. Preserve the full stem, question qualifiers, stated number of choices and
   option order. Store the actual option letters in `answer_unit.mcq_options`.
   If labels are numeric, map them one-to-one to upper-case letters in order
   and retain the original labels in the question and response. Never invent a
   missing choice. If multiple selections are required, flag the unsupported
   format. The schema accepts a single winner.
2. Identify the proposition being tested. Preserve the exact wording in the
   question record. Set `polarity` to `correct`, `incorrect`, `not`, `except`,
   `best` or `other`. Decide whether the target proposition must be `supported`
   or `refuted`. Target `supported` for `correct` or `best` and `refuted` for
   `incorrect`. Set `target_verdict` for `other`. For `not` and `except` the
   default is `refuted`, which can be overridden by an explicit target.
   Apply the stem's negation once, accounting for negatives inside
   the options. Do not equate an unproven statement with a false one.
3. Plan candidate passages across **all** options before freezing access.
   A named document does not grant access. Check a precedent only where its
   actual terms could decide the claim. Evaluate each option independently
   against the same facts, period and applicable rule.
4. For each letter record at least one `mcq_subclaim` and exactly one
   `mcq_option_conclusion`. Assign every resolved row its `route_ids`.
   Evaluate subclaims as `supported`, `refuted` or `materials do not resolve`.
   Keep an inseparable nested expression as a single proposition. When
   combining several subclaims, record `logic` on the conclusion. Use `all`
   for joint requirements, `any` for inclusive “or”, `neither` when all must
   be false or `exactly_one` for an exclusive choice. Check exceptions and
   absolute terms before deciding the truth of each proposition.
5. For a `best` question only, a true but less responsive alternative can
   have the conclusion `partly true but not best`. Give a specific
   `ranking_reason` tied to the question’s criterion. Do not use a comparative
   verdict to conceal an unknown, a false proposition or a genuine tie.

Check only relevant distinctions. Identify the jurisdiction, date, entity,
taxpayer or customer, obligation, trigger, recipient and exception. Distinguish
knowledge from suspicion, reporting from tax liability, FATCA from CRS and
regulatory guidance from local law. Check threshold equality, currency and
period against the precise passage. Course Appendices 7 and 8 are excluded.

## Commit or stop

If exactly one verdict matches the target and all option conclusions are
resolved, set `selected_option` to that letter.
Set `closest_options` to two distinct declared letters including the selection
and its strongest rival. Test the decisive difference against the exact passage
or independently computed result. Re-read the original stem and match the
selected letter back to the original option text.

For a complete but unresolved question, including a tie or no match, set
`selected_option: null`, `closest_options` to `[]` or two genuine contenders,
`materials_outcome` to `materials do not resolve` and `decision` to `do_not_render`.

For incomplete input record only supplied options, leave the selection null
and use the input gap procedure in `routing-core.md`. No option claims are
needed until the input is complete. In either blocked case state only the
specific obstacle without suggesting a provisional answer. Check the report's
`mcq_blocker` when a validated selection is withheld. Distinguish a question
with more than one match or no match from a gap in the course materials.

## Practice response

After validation, lead with the original label and chosen option. Give the
decisive rule and application, any requested workings and the closest distractor's
specific defect. In a short separate check give the relevant module or appendix,
heading and PDF position. Honour a request for a shorter answer or an option-by-option
explanation. Preserve material qualifications. Avoid routine scores, unused
sources, internal IDs and validation logs. Repeat only for the supplied items.
