# STEP practice bot audit

**31 December 2026 · 2025 course editions · CLI35 and CLI34**

**The broader comparison found no improvement in marks.** On 23 fresh questions, the original bots earned 92/92 and the revised bots 90/92. [See the syllabus check and both deductions](review/SYLLABUS-CHECK.md). The earlier 41/46 to 46/46 gain came entirely from one unsigned checklist.

The two practice bots now use separate subject-specific instructions, document types and validation rules. The [change review](review/CHANGE-REVIEW.md) compares the original and revised packages on identical questions and records the template checks.

**Use the results for revision.** The earlier Routing v2 NO-GO remains in place. Neither course has an independent activation decision, an externally marked unseen exam result or verified permission for AI use in the current assessment. Testing used synthetic items and GPT-6.3 Astra reviewers.

[International Taxation, AML and Compliance](../KnowledgeBase/International-Taxation-AML-and-Compliance-Exam-Bot-Routing-v2-Test/README.md) · [Trustees’ Duties and Investment Management](../KnowledgeBase/Trustees-Duties-Exam-Bot-Routing-v2-Test/README.md)

## What changed for practice

- The bot should give the requested answer first, with short separate verification notes. Calculations belong in the answer. The question controls the required format.
- Each independent sub-part has its own source plan. The bot should identify missing data, preserve material conflicts and still complete independent parts.
- A choice must agree with the question's wording and the evidence recorded for each option. The current format supports single-choice MCQs. A multi-select question needs a different response format and must never be forced into a single letter.
- The checks reject question-only evidence, claims without source links, mismatched page references and declared calculations without workings. The validator looks for a passage and checks the declared links. It cannot judge whether the passage justifies the conclusion or recalculate arbitrary arithmetic.
- The original PDFs and published passages are unchanged. Added notes distinguish a publisher inconsistency from a transcription error. Verify the underlying passage before relying on any editorial note.

## Coverage and evidence

| Check | Taxation CLI35 | Investment CLI34 |
|---|---:|---:|
| Registered files audited, including each manifest | 34 | 53 |
| Files updated in the package | 33 | 41 |
| Modules / reference appendices / whole syllabuses | 11 / 6 / 1 | 12 / 24 / 1 |
| PDF positions in the packaged ranges, including spacers | 438 | 495 |
| Non-empty pages matched to the correct source file and marker | 413 | 465 |
| Footnotes matched to source page | 299 | 221 |
| Manual outline entries checked with the actual validator | 644 | 382 |
| Restored layout headings checked with the actual validator | 12 | 49 |
| Independent routing scenarios | 8 | 8 |
| Standalone tests passed | 82 | 76 |
| Clean package and fresh build checks | Pass | Pass |

**205 automated tests passed** across the two packages and 47 repository tests. The total counts each test once. The 16 routing scenarios are a separate qualitative check.

The full source comparison checks all 878 non-empty pages, including 32 syllabus pages, against the verified conversions. The conversion checks use the original PDF text layer. Matching the text does not prove that every table, image, sign or line break survived correctly. Visual review targeted higher-risk pages, including all ten structured-product term sheets, rather than every page. The tax files have 52 page-specific checks. The investment files have 26 reading aids, including restored formulas and notes about inconsistent examples.

The original package checks passed even with misdirected references. Six repository checks initially failed because they expected retired split archives. Builds now use verified conversions directly, check any complete archive present and test image rendering in memory. During the audit, passing each outline and transcription heading through the validator exposed seven missed tax headings and five unfindable accounting transcriptions. All twelve are now locatable by their indexed page.

Full file inventories and hashes are in the [tax manifest](../KnowledgeBase/International-Taxation-AML-and-Compliance-Exam-Bot-Routing-v2-Test/SOURCE-MANIFEST.json) and [investment manifest](../KnowledgeBase/Trustees-Duties-Exam-Bot-Routing-v2-Test/SOURCE-MANIFEST.json). Each package has 15 supporting files plus its manifest, covering course instructions, map, adapters, checklist, schema, scripts and tests. Finder metadata is excluded.

## International Taxation, AML and Compliance

[Open the tax routing map](../KnowledgeBase/International-Taxation-AML-and-Compliance-Exam-Bot-Routing-v2-Test/Content.md). M denotes a manual module and A a course appendix. Each page reference is a PDF position in its own volume. The table records retrieval decisions from the 2025 course materials. These are not current-law conclusions.

| Scenario tested | Where to look | What can change the answer |
|---|---|---|
| Cayman transfer after suspected foreign tax evasion | M2 pp. 45, 48–49, 54, 58–61 · A2 pp. 12–13 · M1 pp. 26–29 | Test the date, predicate, suspicion, reporting and consent separately. A2 repeats a section reference. Do not infer a missing citation or clearance period. |
| Offshore trustee directly served with an unexplained wealth order over UK property | M3 §1.6.2 p. 71 · M10 pp. 273–274, 298 · M1 pp. 27–28 | Service on the trustee differs from a request by the settlor's lawyer. M11 p. 328 points to the wrong module. |
| Company with competing residence claims | M5 pp. 122–129 and n. 121 · M4 pp. 94–97 | Check incorporation, actual control and applicable treaty wording before choosing any tie-breaker. |
| Exactly 25% ownership, FATCA and CRS | M6 pp. 164, 168, 171–172, 180, 183–184, 187 | Check inclusive versus strict wording, the managed-company context and effective control. FATCA passages give 31 May and 30 September. Do not use CRS to settle the conflict. |
| Continuity plan with no likelihood scale | M7 pp. 200–204, 211–213 | The 1–10 example concerns impact. A risk plan can use the stated qualitative guidance without inventing a scoring formula. |
| Outsourced TCSP records and conflicts | M9 pp. 262–263 · A3 pp. 30–31, 35–36, 39–41 · M8 pp. 220–222 | Check board duties, access, conflicts and professional membership separately. A standard alone does not establish local enactment. |
| Accounts, reasons and a data access request | M10 pp. 279–290, 300–302 | Keep the three requests separate. Section 2.4 p. 290 excludes preparation of trust and underlying-company accounts from the examinable syllabus. The duty to account remains relevant. |
| UK land acquired by trustees or a company | M11 pp. 325–329 | Check legal owner, tax, date, tenure and each register independently. Distinct acquisitions may engage both routes. |

**Other repairs.** FATCA Tasks 6.1–6.4 are on manual pp. 174–176. CRS Tasks 6.5–6.8 are on pp. 187–189. Module 4 p. 113 now distinguishes the no-permanent-home branch from the two-home branch. Module 6 preserves the p. 163 Type C definition despite the shorter lists on pp. 167 and 170. A4 p. 71 now includes the previously incomplete fixed-asset and equity rows. Its p. 56 example still has ambiguous labels. The reconciled totals are a check against double-counting. A6 is a dated sanctions reference. The bot excludes the separate solution appendices and manual answer key.

## Trustees’ Duties and Investment Management

[Open the investment routing map](../KnowledgeBase/Trustees-Duties-Exam-Bot-Routing-v2-Test/Content.md). The same M and A convention applies.

| Scenario tested | Where to look | What can change the answer |
|---|---|---|
| Manager appointment with missing fee schedule | M1 pp. 40–44 · M5 pp. 153–159 · A10 pp. 35–44 | Separate power, selection, mandate and supervision. Fee and authorised-person attachments A and B are absent. A12 concerns a differently named fund. |
| Rolling inflation objective and residential use | M2 pp. 59–63 · A22A pp. 149–151 · A23 pp. 153–155 | Select the applicable policy. A22 serves a different mandate. A23 is a risk questionnaire with no scoring key. Two choices each account for only 75% of outcomes. |
| Commercial paper, bond ratings and discount | M3 pp. 81–84 · A2 p. 7 · M4 p. 100 · A3 p. 9 | M3 p. 84 misdirects the reader. Respect agency order and the blank Moody’s default cell. The T-bill task alone cannot set the commercial-paper day count. |
| Put hedge with premium and multiplier | M6 pp. 173–175, 182–184 | Separate the quoted premium from the settlement multiplier. One contract's result does not establish the hedge size. |
| Fund redemption on 45 days’ notice | M7 p. 212 · A12 pp. 52, 67–69, 82, 85 | Compare 90 days in the body with 30 in the schedules, the form's incorporation language, dealing date and exceptions. Preserve the conflict. |
| Capped airbag after a 30% fall | M8 pp. 242–244 · A14 pp. 106–108 | Different terms apply to the two examples. A14's displayed formula gives 85% of capital, while its worked example gives 70%. Show both readings if decisive. |
| Family company, ratios and LP control | M10 pp. 283–291 · A17 pp. 130–134 · M9 pp. 260–263 · A16 §2.2 p. 116 | Distinguish shareholder oversight, board management and LP restrictions. Use the course-specific liquidity ratio. A18 figures apply only to the named example. |
| Sale of a painting to trustees | M12 pp. 321–328, especially p. 322 n. 202 · A21 pp. 143–144 | The deed’s schedule precedes a short bill of sale. Its incorporation of the gift wording needs explicit review. Separate title, registration, inventory and insurance. |

**Other repairs.** The map corrects the questionnaire and policy references on manual pp. 60 and 157 and the transfer reference on p. 322. A22 §3.2 now reads in its proper order. The floating-rate example on p. 96 now flags 3.35% plus 45 basis points as 3.80%. The manual’s HBOS contribution row on p. 160 remains irreconcilable as printed. The bot should explain a discrepancy rather than supply a guessed correction.

## Limits and reproducibility

The checks covered both answer-only folders, output of the build templates, local validators and the macOS isolation workflow. The first nine agents reviewed sources, routing, instructions and testing. Two of them checked the 16 retrieval scenarios above. Separate fresh agents then attempted and marked complete practice items, as recorded in the change review. The sandbox tests used disposable questions and synthetic marking files. Direct workspace practice cannot prove blind isolation. The optional split solution archive is absent from this checkout.

For an accuracy comparison, reserve unseen questions and a marking scheme before testing. Give each version the same questions in separate fresh sessions, withhold the marking materials until answers are locked and have an independent marker score each sub-part. Record wrong choices, omitted issues, unsupported claims, calculation mistakes and abstentions separately. Preselecting the correct files gives the answerer a clue, so measure unaided source selection separately.

[Reproduce the checks](README.md) · [Controlled testing and marking](BLIND-WORKFLOW.md)
