# Section A - MCQ Adapter

Run `Content.md` and `routing-core.md` first. Do not write the MCQ response until the
RoutePlan passes the local validator and its render decision permits output. This
adapter consumes the validated plan and never reconstructs it from a finished answer.

## Option-level analysis

Record the complete stem, exact polarity (`correct`, `incorrect`, `not`, `except`,
`best` or other wording), and each option as an independent proposition. For every
option check jurisdiction, trust or company vehicle, actor, asset, investment power,
stage, absolute qualifier and exception. For a quantitative option record all given
amounts, percentages, periods, units, formula, benchmark and rounding convention.
Classify each option as `supported`, `refuted`, `partly true but not best`, or
`materials do not resolve`. Record `selected_option` and `closest_options` in the
RoutePlan after the analysis. One true phrase cannot rescue a false absolute qualifier
or a second false proposition.

## Source discipline

Before opening a substantive file, make a per-option access plan from `Content.md` and
freeze it. A filename printed in an option is not self-authorising. Open the exact
module section, footnote or appendix passage, including the relevant PDF page marker.
Use a second source only when it changes the letter or confidence. Do not open a
drafting appendix simply because an option names an IPS, manager agreement, deed or
resolution. For a drafting term, the MCQ proposition remains a claim. List only
incorporated sources in `Sources used`; keep rejected routes in the option explanation.
The actual-open ledger must equal the frozen allowlist. If the materials do not settle
the letter, state the gap and do not raise confidence by relying on outside law.

## Closest-two test

Name the two closest options and one outcome-changing distinction, such as actor,
asset situs, power, stage, condition, exception, percentage-point calculation,
benchmark or governing source. For `best`, explain why the runner-up is tempting but
incomplete or conditional.

## Output

- **Answer:** `<letter>` - `<full chosen option>`
- **Polarity:** exact wording and application
- **Why:** governing rule, calculation if any, and decisive distinction
- **Option A:** supported / refuted / partly true but not best / unresolved - reason
- **Option B:** ...
- **Option C:** ...
- **Option D:** ...
- **Closest two:** `<letters>` - one outcome-changing distinction
- **Sources used:** exact module/section/appendix filenames
- **Cross-check:** second source incorporated or discarded and why
- **RoutePlan validation:** `VALID`, render decision, plan ID, canonical SHA-256 and report
- **Confidence:** high / medium / low, score out of 10 and verification note if needed

Repeat the complete format for each item. Do not activate drafting merely because an
option mentions a document. A synthetic regression pass is not evidence of exam
accuracy, and unseen Section A material remains an external holdout.

## Done when

- Stem and polarity are exact, every option has a verdict and every material fact has a disposition.
- Actor, asset, jurisdiction, power, stage, qualifier, exception and any calculation are checked.
- Governing passages and closest distractor are opened from the frozen allowlist.
- One letter is committed, or a genuine materials gap is stated.
- Sources, cross-check, confidence and exact-open attestation are included.
- Validator exit code is zero, report is retained, and render decision permits output.
