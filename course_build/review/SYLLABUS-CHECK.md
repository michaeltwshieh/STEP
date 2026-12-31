# Independent syllabus check

**The original bots earned 92/92 and the revised bots earned 90/92.** The versions tied on 21 of 23 questions. The revised tax bot lost one mark on each of the remaining two. The new comparison did not reproduce the earlier gain.

This test asked whether the gains on the earlier 46-mark exercise carried over to fresh situations. It was run after both versions were frozen. The earlier exercise deliberately revisited known defects and should be interpreted separately.

| Course | Original | Revised | Change | Higher / same / lower |
|---|---:|---:|---:|---:|
| Investment | 48/48 | 48/48 | 0 | 0 / 12 / 0 |
| Tax, AML and compliance | 44/44 | 42/44 | -2 | 0 / 9 / 2 |
| Combined | 92/92 | 90/92 | -2 | 0 / 21 / 2 |

## Why the revised tax bot lost two marks

- **Tax A, item 4.** The answer identified the relevant local controls but described their consistency with FATF standards generally. The criterion required an explicit pairing, such as connecting the temporary hold on the funds to the asset-freezing standard. The two initial markers disagreed, and a third marker confirmed the deduction.
- **Tax B, item 2.** The answer chose the correct civil recovery outcome and explained the civil standard of proof. It omitted the requested contrast with criminal confiscation following conviction. Both markers deducted one mark.

There were no validation failures on either side. Both deductions were for incomplete explanations. The original version reached the maximum on every item, leaving no room for the revised version to earn more. This ceiling effect limits how well this exercise can detect improvement.

## Results by question

Each question was worth four marks. Module numbers refer to the course manuals. The outcome number counts the learning outcomes in their published order, including sub-points.

| Set | Item | Module | Outcome | Topic | Original | Revised |
|---|---:|---:|---:|---|---:|---:|
| Investment A | 1 | 3 | 3 | Money market instruments | 4 | 4 |
| Investment A | 2 | 6 | 2 | Exercise and settlement of options | 4 | 4 |
| Investment A | 3 | 12 | 1 | Delivery of chattels | 4 | 4 |
| Investment A | 4 | 8 | 4 | Structured product diagram | 4 | 4 |
| Investment A | 5 | 5 | 2 | New issue and trading | 4 | 4 |
| Investment A | 6 | 4 | 9 | Bond selection and monitoring | 4 | 4 |
| Investment B | 1 | 9 | 2 | Private equity stages | 4 | 4 |
| Investment B | 2 | 1 | 5 | Delegation and review | 4 | 4 |
| Investment B | 3 | 11 | 5 | Property diversification | 4 | 4 |
| Investment B | 4 | 10 | 12 | Business succession | 4 | 4 |
| Investment B | 5 | 2 | 5 | Allocation and risk | 4 | 4 |
| Investment B | 6 | 7 | 1 | Collective investment | 4 | 4 |
| Tax A | 1 | 8 | 4 | Financial regulation | 4 | 4 |
| Tax A | 2 | 10 | 5 | Disclosure to a foreign court | 4 | 4 |
| Tax A | 3 | 1 | 4 | Jersey reporting | 4 | 4 |
| Tax A | 4 | 2 | 5 | Terrorist financing | 4 | 3 |
| Tax A | 5 | 6 | 2 | FATCA reporting | 4 | 4 |
| Tax A | 6 | 9 | 3 | Service provider transparency | 4 | 4 |
| Tax B | 1 | 7 | 3 | Operational risk | 4 | 4 |
| Tax B | 2 | 3 | 2 | Civil recovery | 4 | 3 |
| Tax B | 3 | 4 | 1 | Taxable profit | 4 | 4 |
| Tax B | 4 | 5 | 4 | Corporate residence | 4 | 4 |
| Tax B | 5 | 11 | 2 | EU transparency | 4 | 4 |

## How the comparison worked

1. Both packages were frozen before questions were written. The baseline was Git revision `ad2e62b`. The revised packages used the course-specific RoutePlan 2.1 rules.
2. A reproducible draw selected one learning outcome per module. The seed and outcome numbers are in the score records. Four fresh Astra authors received assigned outcomes and the original extracted teaching text. They had no access through their task materials to the new routing guidance, editorial corrections, earlier exercises or marking outputs.
3. The authors wrote 23 original applied questions and fixed four one-point criteria for each. The set included four multiple-choice items with an explanation. Every question was retained.
4. Eight fresh Astra sessions each used one package to answer one set. The original and revised versions received identical questions. The answerers did not receive the criteria. Failed attempts were retained. The recorded source hashes and validator results were checked separately.
5. Two further Astra reviewers marked each pair against the same fixed criteria, with the labels reversed for the second reviewer. They agreed on 183 of 184 individual scoring decisions. Where they differed, a third review decided the criterion by majority.

## Limits

The sample covers all 23 modules but only one learning outcome per module. It gives all modules the same weight. Some objectives are related to the earlier test, and the two versions share the original course text. A wording check found no eight-word sequence shared with the prior practice prompts or extracted self-assessment question sections. This does not establish conceptual independence.

The question authors, answerers and markers used the same model family. They worked in separate direct sessions with instructions restricting the files they could consult. This does not guarantee filesystem isolation. The markers were not told the versions, although differences in answer format might reveal them. The marks use a synthetic practice rubric with no STEP endorsement. A single run cannot establish repeatability, a statistically reliable change or a likely exam score.

The questions and marking criteria are now available for revision. Treat this set as a known test for future changes. A fresh comparison would need new questions.

[Practice questions](PRACTICE-QUESTIONS.md) · [Separate marking guide](MARKING-GUIDE.md) · [Score records](scores.json) · [Earlier targeted check](CHANGE-REVIEW.md)
