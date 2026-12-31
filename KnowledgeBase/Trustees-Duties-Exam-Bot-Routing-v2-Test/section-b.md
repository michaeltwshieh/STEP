# CLI34 · Section B · Prose, calculations and drafting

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

Treat a requested payoff diagram as analytical work in `PROSE`. Include the
diagram itself with labelled axes, units, payoff or profit basis, events,
dates and any discontinuities. Identify the payoff on either side of each
boundary and show any necessary workings. No signature is required.

For investment advice connect the actual objective, beneficiaries, horizon,
income and liquidity needs, risk constraints and proposed asset to the power
and standard of care. Distinguish appointment, mandate, implementation and
ongoing review. Address only issues material to the question. An underlying
company requires attention to the trustee's shareholder role and any separate
directorship. Do not infer control, an exemption or a power from a title.

## Draft only what was requested

Use the exact applicable precedent or procedural passage. Read the entire
relevant form, including incorporated text and schedules. Preserve operative
wording, required parts and execution structure within the requested scope.
A request for one clause does not call for the whole agreement. Populate
supplied particulars consistently. Do not transplant specimen names, numbers,
powers, assumptions or restrictions into the scenario. Mark unresolved fields
visibly. Avoid inventing a form where the course supplies only principles.

- Choose the investment policy statement by its mandate. Appendix 22 covers
  long-term growth with an allocation exhibit. Appendix 22A addresses
  purchasing power, income and residential property requirements. Compare
  both when the facts could fit either. Verify the selected specimen in full.
  Appendix 23 is a risk questionnaire. Appendix 10 is the management agreement.
- Distinguish Appendix 19 (release and indemnity) from Appendix 20 (trust
  administration). For a chattel transfer check Module 12 and **Appendix 21**.
  PDF p. 143 contains the deed of gift. Page 144 contains a bill of sale
  skeleton that expressly incorporates the preceding recitals and operative
  provisions. The deed’s property schedule precedes the bill on p. 144.
  Use both pages and check the incorporated gift warranty for a sale.
  Preserve its own title and execution wording. Flag abbreviated execution
  details and any mismatch between the specimen and the actual transaction.
  Do not assume consideration, a warranty, delivery or clean title.

## Record the requested document

For a rendered draft set `requested_document_chain.required` to true. Record
one entry per requested instrument in `instruments` and link its `route_ids`
to the incorporated guidance. Record at least one substantive
`operative_components` item. Set `scope` to `complete`, `working` or `extract`.
Use `clause` for a standalone clause. Use the supporting claim ID as
`source_component_id` or give a stable label for a provision in the cited
source. The label does not replace a route and pinpoint. Include attachments
and records only when the task and source call for them.

For a complete specimen, check the actual execution wording. Appendix 22A
p. 151 has separate trustee and investment manager blocks. Appendix 22 p. 146
has a date and signature. Appendices 10 and 20 have two parties signing.
Use `investment_policy_statement` for the selected policy, `agreement` for the
mandate or administration agreement, `questionnaire` for a risk form, and
`deed_of_gift`, `deed_of_release` or `bill_of_sale` for the document requested.
An unsigned outline is a working document. Use only the relevant specimen
routes for each document, even if a comparison involves another example.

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
