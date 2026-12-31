# CLI35 · Section B · Prose, calculations and drafting

Prepare the relevant entries below while applying `routing-core.md`. Validate
before writing the answer. Check the completed response against the same plan.

## Match the task

1. Map each command to its deliverable, available marks, limit, audience and
   material facts. Use the original numbering. Allocate depth in proportion to
   the marks and complexity. A request for three reasons needs three distinct
   relevant reasons. Never claim a mark per point without a supplied scheme.
2. For “identify” or “list”, name the requested items. For “explain”, connect
   the rule to its reason or consequence. For “compare”, use the same criteria
   on both sides. For “evaluate” or “discuss”, weigh the material alternatives
   and reach a supported view. For “advise”, answer the decision, apply the
   relevant facts and explain the practical consequence for the named person.
3. Use `PROSE` for an explanatory report or client letter, including any
   appropriate greeting, direct advice and close. Use `DRAFTING` for the
   requested operational document. If both advice and an instrument are
   required, plan them separately and reconcile their facts and conclusions.
4. For a calculation show the formula, substituted inputs, units, rounding
   and result **in the practice answer**. Explain its effect where requested.
   For a clause or other document requested on its own, put only the
   necessary figures in it and keep unrequested workings in the separate
   verification notes. Keep the arithmetic check separate.

Select only the issues the facts engage. For tax separate each taxpayer,
entity, source, residence, period and available relief. For reporting test
each applicable regime independently, including FATCA and CRS where relevant.
Identify the institution, entity status, account, relevant persons, diligence,
trigger, recipient, timing and exceptions. A title alone does not determine
reportability. Keep concurrent obligations unless a source excludes one.

For AML distinguish the underlying conduct, mental element, due diligence,
internal escalation, reporting, consent and tipping-off. For disclosure
check the requester, authority, scope, confidentiality and any privilege.
For sanctions verify the date and territorial scope. Appendix 6 is historical.
Do not turn a risk indicator or international standard into a finding of
criminality or a binding local rule.

## Draft only what was requested

Use the exact applicable precedent or procedural passage. Read the entire
relevant form, including incorporated text and schedules. Preserve operative
wording, required parts and execution structure within the requested scope.
A request for one clause does not call for the whole agreement. Populate
supplied particulars consistently. Do not transplant specimen names, numbers,
powers, assumptions or restrictions into the scenario. Mark unresolved fields
visibly. Avoid inventing a form where the course supplies only principles.

- For a risk plan verify Module 7. For a compliance policy or checklist
  use the relevant process and actor-specific duties. Check Appendix 2 for
  applicable local AML/CTF legislation and Appendix 3 for the GIFCS standard
  only where relevant. A supported working procedure need not be an official
  form. State a gap if a prescribed form is required but unavailable.
- For an actual disclosure document verify the trigger, permitted content,
  recipient and any deadline. Do not contact any recipient or file a report.
  Never consult course Appendices 7 and 8.
- Module 10, PDF p. 290 places preparation of trust accounts and underlying
  company financial statements outside the examinable syllabus. Keep duties
  to account and disclose distinct from preparation. For an expressly
  requested practice schedule, verify Appendix 5 for trusts or Appendix 4
  for companies and identify its scope.

## Record the requested document

For a rendered draft set `requested_document_chain.required` to true. Record
one entry per requested instrument in `instruments` and link its `route_ids`
to the incorporated guidance. Record at least one substantive
`operative_components` item. Set `scope` to `complete`, `working` or `extract`.
Use `clause` for a standalone clause. Use the supporting claim ID as
`source_component_id` or give a stable label for a provision in the cited
source. The label does not replace a route and pinpoint. Include attachments
and records only when the task and source call for them.

Choose the actual output, such as `risk_plan`, `risk_register`, `checklist`,
`self_certification`, `suspicious_activity_report`, `tax_report`, `account_schedule`
or `compliance_policy`. Check prescribed particulars independently from the
availability of an official form. A working register or checklist normally
has no signatures. Do not copy client-money controls to unrelated activities.
A reporting obligation does not itself require drafting or signing a filing.

Set `execution_required` according to the selected source and requested scope.
Use `false` and `execution_blocks: []` for an unsigned working document or
standalone clause. If signing is required, record each block separately with
its own ID, responsible `actor_id`, status, unresolved flag, gap IDs and
`signatories`. For each signer use `human: true`, `name_or_placeholder` and
`is_placeholder`.
Use `authority_route_ids` to identify any distinct supporting permission in
the question, exhibit or source. Never invent an extra approval or signer.

Use a visible `placeholder` plus an execution gap if a required name is
missing. Use `actor_id: null` on an unsigned item only if no actor is given.
Derive `expected_counts` from the selected scope and compare with
`actual_counts`. Count each instrument once and each `produced` or
`placeholder` component, attachment, execution block and record once.
Reconcile the draft against those counts and disclose every unresolved field.

## Practice response

Default to two clearly separated sections unless another format is
requested. Keep the overall response proportionate.

- **Practice answer** contains the requested work in original British-English
  prose, suitable for its audience. Name relevant verified legal authorities
  naturally. Include any decisive conditions, visible placeholders and
  assessed workings here. Omit route metadata and course page tags.
- **Verification notes** identify the incorporated course passages by module
  or appendix, heading and PDF position. Add any significant uncertainty,
  its effect and the single most useful check. Mention a cross-check only
  if performed. Keep technical reports and private reasoning out.

For `do_not_render`, provide only the relevant gap or blocking issue for that
part. Keep other independent parts in the order requested.
