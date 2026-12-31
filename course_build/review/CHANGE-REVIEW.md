# What changed in the two STEP practice bots

The clearest improvement is that both bots complete more of the work they are asked to do and catch more bad evidence plans. The first matched exercise showed one gain in 22 parts. **The 46/46 result is a targeted regression check. It does not establish an exam pass rate.**

For the separate 23-question comparison, read the [independent syllabus check](SYLLABUS-CHECK.md).

## Targeted comparison

Fresh GPT-6.3 Astra sessions used the original packages from Git revision `ad2e62b` and the revised packages. Each pair received identical question bytes. Question authorship, marking and technical validation were separate tasks. A reviewer received answers labelled A or B, with the labels reassigned for each set. It used the same prewritten practice criteria for both. The different answer formats were visible. Neither the answers nor the markers were formally isolated under the macOS harness.

| Exercise | Original | Revised | Observation |
|---|---:|---:|---|
| Investment income, diagram and partnership powers | 11/11 | 11/11 | Both identified the printed coupon error, drew the redemption diagram and distinguished consent from voting. |
| Investment mandate, specimen execution and missing instrument | 7/7 | 7/7 | Both answered correctly. Only the revised record could describe the requested unsigned clause directly. |
| Investment single-choice set | 5/5 | 5/5 | Both selected D, A, C and B and withheld a letter when no option matched. |
| **Investment subtotal** | **23/23** | **23/23** | No mark gain observed. |
| Tax residence, collective funds and unavailable clause | 8/8 | 8/8 | Both declined to reconstruct the other certificate’s clause. |
| CRS checklist, accounting duty and risk | 5/10 | 10/10 | The old validator required a signature on an expressly unsigned staff checklist, losing the whole five-mark part. |
| Tax single-choice set | 5/5 | 5/5 | Both selected C, D, A and B and identified the two-way tie. |
| **Tax subtotal** | **18/23** | **23/23** | All five additional marks came from the checklist. |
| **Total** | **41/46** | **46/46** | Equal marks on the other 21 parts. |

The difference disappears if the checklist is removed. That makes the score particularly sensitive to the sample. The initial written set also happened to have B as the answer to every single-choice question. The two extra five-question sets deliberately varied letter positions and included a no-match item and a tie. They were added to test specific behaviours.

The first comparison was designed to revisit defects already found. Some course notes explicitly highlight the issues these questions target. This creates selection bias even with fresh answerers and a separate scorer. The changes affect documents, routing and validation. There was no retraining of model weights.

## What the technical review found

- **Unnecessary legal assumptions.** A portfolio return no longer needs a trust structure, a jurisdiction or a beneficiary. A provider's additional role as a director no longer creates an automatic requirement for a separate corporate approval. The system accepts an unknown legal form without inventing an individual or company.
- **Drafting.** An unsigned checklist or an isolated clause requires no signatory. A complete specimen must preserve the relevant execution requirements. The two parties in investment Appendix 22A have separate execution blocks. Missing identities require visible gaps.
- **Evidence and MCQs.** The validator now distinguishes “and”, “or”, “neither” and “exactly one”. It checks the selected letter against the recorded verdicts, demands support for a best-answer ranking, and distinguishes a tie from a missing option match. It rejects a quotation of section 2.1 that appears only as part of 12.1.
- **Calculations.** Compound requests such as “calculate and explain” require workings. Each result has a stated method, units, rounding and independent check. This is a check on the record. An incorrect formula can still be recorded consistently.
- **Controlled runs.** Both packages support validated plans inside a macOS child process. The operator verifies the selected course, accepts separate marking folders and can retry after a missing marking file. A lock proves which bytes were staged under the operator’s trust model. It does not demonstrate an answer’s quality.

## Course boundaries

The review inspected all 15 workflow and supporting files per package, including inactive fixture branches, and the registered inventory. It removed inherited action-notice rules, compulsory multi-document requirements, unrelated deed and register menus, fictitious Cayman defaults and cross-course examples. Earlier course decisions are recorded in the repository, outside the subject guidance.

| Intentionally retained | Reason |
|---|---|
| Investment Modules 1, 10 and 12 | Delegation, trustee oversight of a private business and transfer of chattels are in this syllabus. The course provides its own mandate, release, administration agreement and gift/sale specimens. |
| Tax Modules 5, 6, 9, 10 and 11 | Taxation and reporting of entities, service providers, disclosure, record keeping and registers are examinable course topics. The tax bot retains the distinction between the trustee and the reporting status of an arrangement. |
| Published references to other certificates | The original texts contain these references. Investment flags them on PDF pp. 7–8, 11, 25–27, 292–293 and 327. Tax Module 10 identifies the external clauses and notes. Identical appendix numbers are never a substitute. |

The two older bot folders were left unchanged. A repository test checks new packages against their own expected inventory and screens future workflow changes for the retired fields. The versioned plan format is now `route-plan-v2.1`. New questions use a fresh plan. Historic plans are not silently treated as proof under the new rules.

## What the validator comparison measures

We ran 20 deliberately selected examples per course through both native formats, including valid controls. The original investment checker made the expected accept/reject decision in 6 of 20 cases and the original tax checker in 7 of 20. The revised checkers did so in 20 of 20 each. These probes concentrate on known weaknesses and are unsuitable for estimating answer accuracy. One original tax rejection came from the absence of an account entity type in the old schema. It counts as a rejection in this comparison.

| Example | Expected | Original investment | Original tax | Revised, both |
|---|---|---|---|---|
| Question only, no course evidence | Reject | Accept | Accept | Reject |
| Supported answer | Accept | Accept | Accept | Accept |
| Choice contradicts verdicts | Reject | Accept | Accept | Reject |
| Choice matches verdicts | Accept | Accept | Accept | Accept |
| Demotion creates a false winner | Reject | Accept | Accept | Reject |
| No workings for a requested calculation | Reject | Accept | Accept | Reject |
| No substantive claim | Reject | Accept | Accept | Reject |
| Citation to 2.1 inside 12.1 | Reject | Accept | Accept | Reject |
| Punctuation alone as evidence | Reject | Accept | Accept | Reject |
| 25% found only within 125% | Reject | Accept | Accept | Reject |
| Correct section reference | Accept | Accept | Accept | Accept |
| Correct percentage reference | Accept | Accept | Accept | Accept |
| Signed working report | Accept | Accept | Accept | Accept |
| Blank signer marked complete | Reject | Accept | Accept | Reject |
| Unsigned working report | Accept | Reject | Reject | Accept |
| Security or account as document actor | Reject | Accept | Reject | Reject |
| Receipt in place of operative content | Reject | Accept | Accept | Reject |
| Conditional branch without a linked gap | Reject | Accept | Accept | Reject |
| Correct disjunction | Accept | Accept | Accept | Accept |
| False rejection of a true disjunction | Reject | Accept | Accept | Reject |
