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

**Strict selection.** If exactly one verdict matches the target and all option
conclusions are resolved, select that letter and omit `practice_choice`.
Keep the literal verdicts and the original polarity in every mode.
Set `closest_options` to two distinct declared letters including the selection
and its strongest rival. Test the decisive difference against the exact passage
or independently computed result. Re-read the original stem and match the
selected letter back to the original option text.

**Best available practice choice.** For a complete, positive qualitative question,
consider whether an ordinary assumption or a small wording qualification leaves
one uniquely defensible answer. “Likely” or “typically” may indicate that an
ordinary reading is wanted. Those words alone never justify choosing a letter.

- Keep the literal course rule and option text intact. Record the limited
  proposition and its conclusion as `materials do not resolve`. Never relabel a
  contradicted proposition as uncertain. Exactly one conclusion may be uncertain.
  Either select the unique supported option and show why the uncertain rival
  is weaker, or select the uncertain option only when the course supports its
  ordinary reading and every other option is refuted. Include the uncertain
  option in `closest_options`.
- Withhold if another reasonable reading could change the winner, the premise
  is missing, there is no course basis, two answers compete equally, or the
  choice would require guessing. Never use this exception for a negative stem,
  exact wording, calculations, figures, thresholds, deadlines, explicit
  jurisdictional rules, or to reverse the polarity. Record any relevant
  jurisdiction in `jurisdiction_factors`. Do not drop it to enable this path.
- Put `practice_choice` on `answer_unit` only for this path. Set `basis` to
  `ordinary_assumption` or `minor_wording`. State `qualification`, `literal_rule`,
  `limitation`, `why_selected` and `why_rival_weaker`. Set `general_qualitative`
  and `uniquely_defensible` true only if both tests hold. Use `rule_route_id`
  for the selected conclusion’s incorporated course passage. In `literal_rule`
  quote a short, exact excerpt from that page. Link all uncertain
  claims to the actual supporting passages via `route_ids`. Record a conditional
  gap covering their IDs only. Use `input_complete: true`, `conditional answer`
  and `render_with_placeholders`. No other unresolved issue may remain.

**Withhold.** For a complete question with no defensible selection, set
`selected_option: null`, `closest_options` to `[]` or two genuine contenders,
`materials_outcome` to `materials do not resolve` and `decision` to `do_not_render`.

For incomplete input record only supplied options, leave the selection null
and use the input gap procedure in `routing-core.md`. No option claims are
needed until the input is complete. In either blocked case state only the
specific obstacle without suggesting a provisional answer. Check the report's
`mcq_blocker` when a validated selection is withheld. Distinguish a question
with more than one match or no match from a gap in the course materials.

## Practice response

If the valid report says `best_available_practice`, lead with **Best available
practice choice — [letter]**, followed by the original option. Give the literal
course rule and precise source, the assumption or wording caveat, the limitation,
why this choice fits and why the closest rival is weaker. Keep this qualification
visible even for a short answer. Do not present the choice as unconditionally correct.

For a `strict` selection, lead with the original label and chosen option. Give the
decisive rule and application, any requested workings and the closest distractor's
specific defect. In a short separate check give the relevant module or appendix,
heading and PDF position. Honour a request for a shorter answer or an option-by-option
explanation. Preserve material qualifications. Avoid routine scores, unused
sources, internal IDs and validation logs. Repeat only for the supplied items.
