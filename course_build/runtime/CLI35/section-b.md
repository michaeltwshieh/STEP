# Section B - prose and drafting adapter

Run `Content.md`, `routing-core.md` and the RoutePlan validator before drafting. The
adapter never repairs a failed plan. A valid plan is a structural gate, not evidence
that an answer is legally correct or exam-accurate.

## Sub-part adapter

Split the question by sub-part, command word, marks, facts and requested deliverable.
Set `PROSE` for advice, analysis, discussion, comparison or assessment. Set
`DRAFTING` for a requested compliance policy, risk plan, CDD checklist, account
schedule, report, disclosure, resolution, notice or other operative instrument. Open
the named appendix before drafting. Count its clauses, fields, schedules, signatures
and execution blocks. Preserve the source's parties and blanks. Do not invent a form,
reporting threshold, tax rate, filing, treaty, regulator deadline or attachment absent
from the package. Advice about an existing document remains prose.

## Application and calculations

Build a coverage list from the command word, marks, facts and governing module, then
apply each rule to the supplied taxpayer, customer, entity, account, controlling
person, date, jurisdiction and reporting period. Keep classification, onboarding,
CDD, monitoring, disclosure, filing, investigation, enforcement and review stages
distinct. For any threshold, tax, percentage, exchange, risk score or deadline show
inputs, units, formula, source and rounding in the private check panel. Do not merge
FATCA, CRS, AML, sanctions, tax residence, exchange-on-request or confidentiality
branches without facts selecting the same regime. Do not import current web law to
close a gap.

Appendices 7 and 8 are worked FATCA and CRS solutions. They are excluded from
all answer inputs. If an authorised post-answer evaluation opens one, record
that phase separately from the answer source ledger.

## Assessed workings and review

When the question asks for a calculation, show the formula, substitutions, units, rounding and result in the answer. Explain what the number means for the decision. Independently check signs, periods, denominators and totals in the review panel. Use the local layout transcription to check fractions and table columns. Flag unresolved ambiguity. If a figure is unreadable, identify the missing input instead of guessing.

For a multipart question, keep each part's labels and answer in order. Scale the analysis to the marks. A client letter needs an appropriate greeting, advice addressed to the client and a close. For a comparison, apply the same criteria to both alternatives. For an operative document, insert the supplied particulars consistently and flag every unresolved blank. Do not turn a request for advice into a form.

## Writing and citation

Write in the candidate's own British-English prose, with direct application and no
free-standing exposition. Reword substantive law and avoid invented authorities. Name
only cases, Acts, sections, regulations, standards and concepts found in the opened
materials. In prose, cite the authority in the normal form and relate it to the facts.
Do not cite the course manual, page numbers or route metadata in `SUBMIT THIS`. A
drafted precedent follows the opened appendix's wording and structure.

## Output format

Return two blocks.

`SUBMIT THIS` contains only the complete submit-ready answer. It must contain each
requested sub-part, any requested document in the appendix's structure and no source
tags, route IDs, private checks or unsupported assumptions.

`DO NOT SUBMIT - for your check` contains:

- coverage and any unticked item with its reason;
- authorities cited and exact source files and headings used;
- the independent second-module cross-check and relevance verdict;
- RoutePlan `VALID`, render decision, plan ID, canonical hash and validation report;
- risk and confidence;
- every materials gap and the `Verify:` action required.

## Done when

- Every sub-part and command word is answered, and every material fact is applied.
- Drafting used the exact opened appendix, including all operative parts and execution.
- Coverage, authorities, sources, second pass and gaps are recorded in the check block.
- The answer has a conclusion where the question calls for analysis and no unsupported authority.
- Numeric work shows inputs, formula, units and rounding.
- The submitted block contains no source tags, page references, markdown residue or private metadata.
- The validator returned zero and the render decision permits output. A `render_with_placeholders`
  answer visibly labels every unresolved placeholder; `do_not_render` produces no substantive answer.

Before an upload, run `submission-checklist.md`.
