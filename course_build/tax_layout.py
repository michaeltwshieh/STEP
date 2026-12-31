"""CLI35 reading aids for the supplied edition, keyed by one-based PDF position.

Preserve published text, including its inconsistencies. Distinguish editorial
checks from source passages. Only redundant machine-generated views may be
removed. This module has no dependency on solution files or combined sources.
"""

from __future__ import annotations

import re


_MARKER = "## Verified layout transcription"

# Each key identifies the page where a reader needs the check. Cross-references
# locate the exact passages to compare, never a substitute source of law.
_MANUAL_CHECKS = {
    10: (
        "The cash reporting figures in §2.1 are examples by jurisdiction. Check suspicion and reporting "
        "separately under §§4.4 and 4.6 (PDF pp. 20–22, 26–27). A smaller deposit can still be "
        "suspicious."
    ),
    15: (
        "Footnote 11 gives a 30-day TRS period. For a dated registration question also check Module 11 "
        "§§6.4–6.4.2 (PDF pp. 325–326), including the September 2022 update. Distinguish creation, "
        "changes and existing trusts."
    ),
    27: (
        "The final paragraph concerns liability for disclosure. Separately check continued dealings and "
        "consent (PDF p. 26), tipping off (p. 28) and civil exposure for assistance (p. 29 and Module 2 "
        "§4.5, p. 58)."
    ),
    42: (
        "The $10,000–$100,000 range describes typical transfers. It sets no reporting threshold. The "
        "CTF freeze provision in §1.5 continues on PDF p. 43 through the Reporting Authority’s "
        "instructions."
    ),
    49: (
        "Read §3.4.3.1 across PDF pp. 48–49. The opening no-duty statement describes the earlier Cayman "
        "position. The text then introduces the 1 December 2017 tax fraud amendment and gives a "
        "different result."
    ),
    53: (
        "The FATCA summary runs two alternatives together after ‘substantial presence test’. Separate "
        "the individual account from the offshore company account. This page says ‘50% or more’ of "
        "profits. Compare Module 6 PDF pp. 162 and 168 (‘more than half’ of earnings) before deciding "
        "an exact 50% case."
    ),
    69: (
        "For the UK UWO, keep the £50,000 minimum, respondent categories and grounds in §1.3 separate. "
        "Section 1.4 runs on to PDF p. 70. Non-compliance creates a presumption, with a separate "
        "forfeiture application. See §1.5 for recognition abroad."
    ),
    87: (
        "Use demand at the price paid by the buyer ($1,100) and supply at the importer’s net price "
        "($900). Both give 9,000 phones per week. The $200 difference is the tax per phone. Reading a "
        "single post-tax row would give different quantities."
    ),
    113: (
        "Under §7.3.1.1 a permanent home in only one state resolves treaty residence. With homes in "
        "both states test centre of vital interests. With neither, go straight to habitual abode "
        "(§7.3.1.3). Check nationality and mutual agreement only if needed. Section 7.3.3 (PDF p. 114) "
        "deals separately with third countries."
    ),
    128: (
        "Read the quoted Article 4(3) with PDF p. 129 and footnote 121. The module allows treaty "
        "parties to agree a different test and recognises unresolved dual residence. Check the treaty "
        "facts before applying the quoted wording."
    ),
    162: (
        "At exactly 50% passive earnings, compare the strict ‘more than half’ here and on PDF p. 168 "
        "with Module 2 §3.5.1 (PDF p. 53), which says ‘50% or more’ of profits. Identify the measure "
        "and flag the boundary if decisive. The Type B gross-income and management tests are separate "
        "(pp. 167, 170)."
    ),
    163: (
        "FATCA §2.1 expressly includes Type C collective investment vehicles. The lists on PDF pp. 167 "
        "and 170 mention only Types A and B, but the fund example on p. 169 still requires reporting. "
        "For CRS see the separate three-type list on p. 179."
    ),
    165: (
        "Use the individual and entity headings in §2.3.1 and check the specific Passive NFFE "
        "paragraph. A US controlling person and a non-US entity are separate subjects. The FATCA "
        "shorthand on PDF p. 178 is ambiguous about W-8BEN. CRS prescribes particulars and does not "
        "require these IRS forms."
    ),
    166: (
        "Read footnote 130. For pre-existing individual accounts the lower band exceeds $50,000 and "
        "includes $1,000,000. The high band exceeds $1,000,000 in aggregate. The below/above wording "
        "leaves exactly $50,000 unresolved. These review bands alone do not determine reportability."
    ),
    167: (
        "This page excludes pure cash from Financial Assets, yet expressly includes depository "
        "accounts. The bank deposit example on PDF p. 169 treats the bank as reporting. Test the "
        "account separately from assets used to classify an Investment Entity."
    ),
    168: (
        "FATCA conflict. Section 2.4.1 says 31 May of the following year and mentions IRS registration. "
        "Section 2.4.7 (PDF p. 172) says 30 September and distinguishes Model 1 local registration from "
        "Model 2 IRS registration. Both passages discuss FFI reporting. The text does not establish two "
        "successive filing dates. Flag any unresolved deadline."
    ),
    170: (
        "Sections 2.4.3–2.4.5 (PDF pp. 169–171) give alternative classifications. Test both gross "
        "income from investment in Financial Assets and management by another FI for Type B. Keep the "
        "account provider’s treatment distinct from the entity’s own filing position. Compare §2.4.6 on "
        "p. 172 before claiming duplicate reporting."
    ),
    172: (
        "FATCA §2.4.6 uses ‘more than 25%’ generally and ‘at least 25%’ for a managed company. At "
        "exactly 25% state which passage applies and test effective control separately. Section 2.4.7’s "
        "30 September deadline conflicts with 31 May on PDF p. 168. The list of reportable data appears "
        "on p. 168. The cited §2.4.6(a)–(b) instead tests control."
    ),
    173: (
        "The run-in headings are §2.4.7.1 Offshore companies (PDF p. 172), §2.4.7.2 Offshore trusts and "
        "§2.4.7.3 Offshore foundations. Distinguish equity interests from passive entity control. Check "
        "actual protector powers, fixed rights and discretionary receipts for the year. Section 2.4.8 "
        "continues on p. 174 and requires an election for trustee reporting in place of the trust."
    ),
    178: (
        "CRS §3.3.2 uses ‘less than’ and ‘above’ $1 million. Exactly $1 million is unspecified here. "
        "Keep the review procedure separate from reportability and from FATCA footnote 130. For CRS "
        "filing see §3.4.8 (PDF p. 187)."
    ),
    180: (
        "CRS §3.4.1 says ‘25% or more’. Section 3.4.6 (PDF p. 184) says ‘more than 25%’. At exactly "
        "25%, flag the difference and check independent control. Neither phrase sets a minimum for "
        "reporting an Investment Entity’s own equity interests."
    ),
    184: (
        "CRS ownership boundary. Compare ‘more than 25%’ here with ‘25% or more’ on PDF p. 180. Check "
        "effective control independently. The individual and passive entity lists describe different "
        "account holders. Sections 3.4.6.1–3.4.6.3 deal separately with an RFI’s own equity interests."
    ),
    185: (
        "Section 3.4.6.3 restarts the numbering at (i) and (ii). There are four categories to check, "
        "including the two beneficiary categories. Preserve the distinction between rights to periodic "
        "distributions and actual discretionary receipts. For a trust, also check the trustee election "
        "and underlying company separately on PDF p. 186."
    ),
    186: (
        "The last paragraph addresses providers that treat the underlying company as a Passive NFE "
        "despite its own classification. Compare PDF p. 183, which excludes reporting other RFIs. State "
        "who is classifying each account and how. The trust’s election does not settle the company’s "
        "position."
    ),
    202: (
        "Section 2.2.2 gives an illustrative 1–10 impact scale and traffic-light categories. It "
        "supplies no fixed multiplication rule, weights or colour cut-offs. Distinguish any scoring "
        "method supplied by the question from the course examples."
    ),
    220: (
        "Voluntary STEP membership and a member’s duty to follow the Code are distinct. PDF p. 221 "
        "summarises eight fundamental principles across 16 sections. Footnote 150 links to the Code but "
        "does not reproduce its clauses."
    ),
    228: (
        "The ‘at least 8%’ capital example in §6.2 is specific to European banks in the course text. "
        "Separate prudential requirements from conduct rules, and check the regulated activity before "
        "applying any numeric test."
    ),
    261: (
        "The GIFCS cross-reference to Module 8 §11.5 points to the Wolfsberg Group. GIFCS is in Module "
        "8 §11.7 (PDF p. 247). The present discussion continues under the printed numbering §2.2.1 on "
        "PDF p. 262. The full Standard is in Appendix 3."
    ),
    290: (
        "Section 2.4 places preparation of trust and underlying company statements outside the "
        "examinable syllabus. For a beneficiary’s request, check the trustee’s duties to keep records "
        "and render current accounts (PDF pp. 287–289 and n.234), local law (§1.2) and any terms "
        "governing form or frequency (§§2.4–2.5)."
    ),
    291: (
        "The audit clause 17.2 here, clause 17.3 on PDF p. 295 and clause 17.4 in footnote 214 on p. "
        "280 refer to a separate Trusts course. This course’s Appendix 1 concerns tax information "
        "exchange. The cited trust instrument is absent."
    ),
    315: (
        "This passage gives 10 July 2026 for 6MLD adoption following the discussion of Directive "
        "2024/1640 (PDF p. 313). Module 1 (pp. 15–16) gives 10 July 2027 in the context of Regulation "
        "2024/1624. Keep the separate register access dates distinct. Flag any unresolved adoption date."
    ),
    318: (
        "The BVI passage uses ‘25% or more’ or other control and separate 15-day periods for the entity "
        "and its agent. Compare the Bahamas (PDF p. 322), DIFC and Hong Kong (p. 323) before "
        "transferring a percentage, deadline or control test between jurisdictions."
    ),
    325: (
        "The 30-day creation or change statement precedes the 1 September 2022 update on PDF p. 326. "
        "For registration, check that update, exclusions, tax liability and the separate Will trust "
        "period. Avoid assuming that every change has the creation deadline."
    ),
    326: (
        "The updated summary specifies 90 days from creation or two years from death for a Will trust. "
        "It mentions a UK-resident trustee for the non-UK business-relationship route. Section 6.4.2 "
        "uses broader conditional wording. Identify the date, trustee residence and independent tax or "
        "land triggers. Distinguish direct land acquisition from acquisition by a company (PDF p. 329)."
    ),
}

_APPENDIX_CHECKS = {
    6: (
        "For exchange on request distinguish the Global Forum’s anticipated relevance standard here "
        "from the treaty and TIEA examples in Module 6 §§1.1 and 1.3 (manual PDF pp. 160–161). "
        "The historical FATCA example applies 30% to US-sourced withholdable income. For the actual "
        "reporting destination under each IGA compare Module 6 §2.2 (manual PDF p. 164)."
    ),
    11: (
        "The Guernsey discussion distinguishes the earlier s.38 wording from the 2010 amendment, and "
        "s.39 from s.40. Section 2.6 is expressly about the Guernsey CJL. Do not infer the effect of "
        "every statute listed in §2.1."
    ),
    12: (
        "Cayman §3.4 distinguishes the predicate definition from the foreign-conduct defences. Check "
        "both limbs of the defence. Section 3.5 distinguishes the substantive offences from s.136 "
        "failure to disclose. Compare Bermuda §6.4 (PDF p. 16) and the Isle of Man §7.4 (p. 18) only "
        "for a jurisdictional comparison."
    ),
    14: (
        "Bahamas citation conflict. Section 4.6 cites FTRA s.14 for the duty and s.20 for failure to "
        "report. Section 4.8 cites s.49 for mandatory reporting while referring back to §4.6. Preserve "
        "this discrepancy if a section number matters. The defensive PoCA s.12 provision is separate."
    ),
    17: (
        "The Bermuda text names the Financial Intelligence ‘Agency’ in §6.6 and ‘Authority’ in §6.8. "
        "Preserve the wording of the relevant passage. It does not establish two separate bodies."
    ),
    27: (
        "The GIFCS Shareholder Controller definition offers alternatives. Exactly 15% meets either "
        "numerical threshold. A holding enabling significant management influence is a separate limb. "
        "Check board independence (PDF p. 30) and client money dual signatures (p. 35) separately."
    ),
    56: (
        "The rule under 400 precedes the line labelled ‘Long-term investments’ at 1,000. The printed "
        "totals reconcile using 500 + 100 + 400 = 1,000, then 1,000 + 100 − 400 = 700 net assets. "
        "Adding the 1,000 a second time would break the balance sheet."
    ),
    58: (
        "The retained earnings paragraph calls the reserve ‘distributable’ and ‘unavailable’ in the "
        "same sentence. For Bermuda the generalisation about share premium also needs footnote 10. That "
        "note distinguishes the prohibition on dividends from share capital or premium from the "
        "separate contributed surplus account and its solvency condition."
    ),
    60: (
        "The Appendix 6 §5.2.4 reference does not match this edition’s sanctions appendix. The matching "
        "‘Schedules and notes to the accounts’ heading is Appendix 5 §5.2.4 (PDF p. 79)."
    ),
    64: (
        "Hackins shows the $2,500,000 Makin Trust loan as long-term but describes it as payable on "
        "demand. Compare §4.2.2 (PDF p. 54) on current classification. Preserve the specimen as printed "
        "and flag the inconsistency for any liquidity calculation."
    ),
    65: (
        "The first two lines complete the Globe trial balance on PDF p. 64. Both $12,000 and $89,600 "
        "are debits. The four prepaid months give $3,000 × 4/12 = $1,000. Allocate $1,500 advice fees "
        "as $1,000 company and $500 trust. See the joined accounts check below."
    ),
    67: (
        "The opening $83,800 continues the Livermore income account on PDF p. 66. Distributions total "
        "$68,000 and leave $15,800 for capital."
    ),
    71: (
        "Read the amounts and printed note numbers separately. The checked table below restores the "
        "fixed assets subtotal and retained earnings. Match notes by title on PDF pp. 73–74 because "
        "some printed references are offset."
    ),
    77: (
        "The company balance sheet cross-reference says Appendix 5 §4.2. In this edition the relevant "
        "heading is Appendix 4 §4.2 (PDF p. 53). The same distinction matters for the company accounts "
        "mentioned on p. 85."
    ),
    80: (
        "The synopsis continues from PDF p. 79. Preserve both beneficiary categories (a) and (b) and "
        "the bracketed accountants’ report. The opening balances are repeated in the checked table "
        "below."
    ),
    81: (
        "The school fee date is printed as 31/09/20__, which is not a valid calendar date. Preserve the "
        "$4,000 item and leave the precise date unresolved. The $10,000 movement is an internal "
        "transfer between bank accounts."
    ),
    85: (
        "The two illustrations are alternatives. The $20,000 is loan capital in one and share premium "
        "in the other. Both total $20,002 including the $2 share capital."
    ),
    87: (
        "This paper states a publication date of 31 August 2022. Treat its figures and examples as "
        "dated. Read §2.2 on freezes with the automatic exemptions and licence applications on PDF p. "
        "89 before making an absolute claim."
    ),
}


_APPENDIX_4 = """
## Verified layout transcription

The following searchable transcription preserves the values and headings from the
original Appendix 4 pages.  It is a reading aid.  The original PDF page remains
the authority for column alignment, signs and presentation.

### Example 1 — balance sheet (PDF p. 55)

| Item | $ |
|---|---:|
| Fixed Assets | 1,000 |
| Current Assets | 700 |
| Current Liabilities | 300 |
| Net Current Assets | 400 |
| Total assets less current liabilities | 1,400 |
| Long-Term Liabilities | (500) |
| Net Assets (Net Worth) | 900 |
| Share Capital | 600 |
| Share Premium | 100 |
| Retained Earnings | 200 |
| Total Shareholders' Equity | 900 |

### Example 2 — balance sheet (PDF p. 56)

| Item | $ |
|---|---:|
| Fixed Assets | 500 |
| Tangible Fixed Assets | 100 |
| Intangible Fixed Assets | 400 |
| Long-term investments | 1,000 |
| Inventory (stocks) | 200 |
| Debtors (trade receivables) | 300 |
| Cash and short-term investments | 100 |
| Total Current Assets | 600 |
| Current portion of long-term loan | 100 |
| Trade Creditors (trade payables) | 300 |
| Accrued expenses | 100 |
| Total current creditors | 500 |
| Net Current Assets | 100 |
| Total assets less current liabilities | 1,100 |
| Long-term loan | 400 |
| Net Assets | 700 |
| Share Capital | 300 |
| Share Premium | 150 |
| Revaluation Reserve | 100 |
| Retained Earnings | 150 |
| Total Shareholders' Equity | 700 |

### Example 4 — profit and loss account (PDF p. 60)

| Item | $ |
|---|---:|
| Income from Investments | 110,000 |
| Expenses | (45,000) |
| Operating Profit | 65,000 |
| Profit on sale of fixed assets | 15,000 |
| Profit before interest | 80,000 |
| Interest payable | (12,000) |
| Profit on ordinary activities before taxation | 68,000 |
| Taxation | (20,000) |
| Profit after Taxation transferred to Retained Earnings | 48,000 |

### Linked company and trust statements (PDF pp. 62–67)

The following arithmetic checks join the split statements. All amounts are dollars.
Subtraction shows how the unsigned expense, loss and distribution lines affect each total.

| PDF page | Statement | Reconciliation |
|---|---|---|
| 62 | Makin Trust income | 94,000 − 5,500 − 75,000 = 13,500 to capital |
| 62 | Makin Trust capital | 100 + 2,500,000 + 10,600 − 1,000 = 2,509,700 |
| 63 | Hackins retained profit | 111,000 − 11,460 + 6,000 − 94,000 = 11,540 |
| 63–64 | Hackins net assets | 2,500,000 + 76,500 − 6,750 − 2,500,000 = 69,750 |
| 64–65 | Globe trial balance | Debits and credits each total 3,011,600 |
| 65 | Globe retained profit | 129,850 − 11,000 − 12,000 − 89,600 = 17,250 |
| 66 | Globe net assets | 2,802,000 + 98,000 − 4,750 − 2,567,900 = 327,350 |
| 64–66 | Globe equity | 100 share capital + 310,000 opening reserves + 17,250 retained profit = 327,350 |
| 66–67 | Livermore Trust income | 89,600 − 5,800 = 83,800 before distributions |
| 67 | Livermore Trust distributions | 38,000 + 30,000 = 68,000 |
| 67 | Livermore Trust transfer to capital | 83,800 − 68,000 = 15,800 |

### John Doe Investments Ltd — balance sheet at 30 June 20__ (PDF p. 71)

| Item | Printed note | Detail $ | Total $ |
|---|---:|---:|---:|
| Land and buildings | 2 | | 4,500,000 |
| Quoted shares | | 2,024,860 | |
| Bonds | 3 | 2,000,000 | |
| Market-linked deposits | 3 | 900,000 | |
| Investments subtotal | 4 | | 4,924,860 |
| Fixed assets subtotal | | | 9,424,860 |
| Debtors and prepayments | | 70,150 | |
| Cash at bank | 5 | 2,244,866 | |
| Current assets subtotal | 6 | 2,315,016 | |
| Creditors and accruals | | (10,400) | |
| Net current assets | 7 | | 2,304,616 |
| Total assets less current liabilities | | | 11,729,476 |
| Provision for liabilities | | | (10,000) |
| Net assets | 8 | | 11,719,476 |
| Share capital | | | 2 |
| Capital reserve | 9 | | 18,427 |
| Revaluation reserve | 10 | | 214,191 |
| Retained earnings | 10 | | 11,486,856 |
| Total shareholders’ equity | 10 | | 11,719,476 |

The subtotal labels describe ruled lines. Preserve both directors’ approval lines
on PDF p. 71. In the notes on pp. 73–74 the headings are 3 quoted shares and
bonds, 4 market linked deposits, 5 debtors and prepaid expenses, 6 cash at bank,
7 creditors and accruals, 8 litigation provision, 9 share capital and 10 changes in equity.

Income statement check (PDF p. 72) — 208,299 − 17,686 − 114,395 + 47,326 = 123,544.
Retained earnings (PDF p. 74) — 11,413,312 + 123,544 − 50,000 = 11,486,856.
The 126,871 revaluation gain and 18,427 unrealised exchange profit go to separate reserves.
""".strip()


_APPENDIX_5 = """
## Verified layout transcription

The following searchable transcription preserves the worked accounting values from
the original Appendix 5 pages.  It is a reading aid.  The original PDF page
remains the authority for column alignment, signs and presentation.

### Opening balance sheet — Doe Discretionary Trust (PDF p. 80)

| Assets | $ |
|---|---:|
| 100,000 shares in Company A at cost | 165,000 |
| 150,000 shares in Company B at cost | 130,000 |
| Bank deposit account | 140,000 |
| Bank checking account | 9,540 |
| Net Assets | 444,540 |
| Capital account | 444,540 |

### Relevant transaction data — current account (PDF p. 81)

| Receipts | $ | Payments | $ |
|---|---:|---|---:|
| Balance brought forward | 9,540 | Accountancy fee | 700 |
| Dividends | 25,000 | School fee | 4,000 |
|  |  | Hospital fee | 7,000 |
|  |  | Deposit account | 10,000 |
|  |  | Bank charges | 40 |
|  |  | Balance carried forward | 12,800 |
| **Total** | **34,540** | **Total** | **34,540** |

### Relevant transaction data — deposit account (PDF p. 81)

| Receipts | $ | Payments | $ |
|---|---:|---|---:|
| Balance brought forward | 140,000 | Balance carried forward | 156,000 |
| Current account | 10,000 |  |  |
| Interest | 6,000 |  |  |
| **Total** | **156,000** | **Total** | **156,000** |

### Extended trial balance — Doe Discretionary Trust (PDF p. 82)

The column pairs below follow the printed order. Each pair shows debit / credit in dollars. A dash means no amount is shown.

| Account | Opening 1–2 | Current 3–4 | Deposit 5–6 | Journals 7–8 | Income 9–10 | Balance sheet 11–12 |
|---|---:|---:|---:|---:|---:|---:|
| Dividends | — | — / 25,000 | — | — | — / 25,000 | — |
| Interest | — | — | — / 6,000 | — | — / 6,000 | — |
| Accountancy fees | — | 700 / — | — | 1,500 / 350 | 1,850 / — | — |
| Legal fees | — | — | — | 150 / — | 150 / — | — |
| School fees | — | 4,000 / — | — | — | 4,000 / — | — |
| Medical bills | — | 7,000 / — | — | — | 7,000 / — | — |
| Bank charges | — | — | — | — | — | — |
| 100,000 shares in Company A | 165,000 / — | — | — | — | — | 165,000 / — |
| 150,000 shares in Company B | 130,000 / — | — | — | — | — | 130,000 / — |
| Bank deposit account | 140,000 / — | 10,000 / — | 6,000 / — | — | — | 156,000 / — |
| Bank current account | 9,540 / — | 3,260 / — | — | — | — | 12,800 / — |
| Accruals | — | — | — | — / 3,600 | — | — / 3,600 |
| Capital account | — / 444,540 | 40 / — | — | 2,300 / — | — | — / 442,200 |
| Totals | 444,540 / 444,540 | 25,000 / 25,000 | 6,000 / 6,000 | 3,950 / 3,950 | 13,000 / 31,000 | 463,800 / 445,800 |
| Income surplus | — | — | — | — | 18,000 / — | — / 18,000 |

The journal detail debits accountancy fees of 1,500 each to income and capital, and legal fees of 150 to income and 450 to capital. Accruals are credited 3,600. The second entry debits capital and credits income by 350 for accountancy fees.

### Extracted income and capital accounts (PDF pp. 83–84)

| Income account item | $ |
|---|---:|
| Dividends | 25,000 |
| Deposit interest | 6,000 |
| **Total income** | **31,000** |
| Accountancy fees | (1,850) |
| Legal fees | (150) |
| **Net income** | **29,000** |
| School fees | (4,000) |
| Medical bills | (7,000) |
| **Net surplus accumulated and transferred to capital** | **18,000** |

| Capital account item | $ |
|---|---:|
| Opening balance at 1 July | 444,540 |
| Accountancy fees | (1,850) |
| Legal fees | (450) |
| Bank charges for document custody | (40) |
| **Closing capital before accumulated income** | **442,200** |
| Accumulated income from income account | 18,000 |
| **Closing balance at 30 June** | **460,200** |

### Closing balance sheet — Doe Discretionary Trust (PDF p. 84)

| Item | $ |
|---|---:|
| Investments | 295,000 |
| Bank deposit account | 156,000 |
| Bank checking account | 12,800 |
| **Total assets** | **463,800** |
| Accountancy fees accrued | (3,000) |
| Legal fees accrued | (600) |
| **Net Assets** | **460,200** |
| Capital account | 442,200 |
| Capitalised income from income account | 18,000 |
| **Total Trust Fund** | **460,200** |

### Underlying asset-holding company financing (PDF p. 85)

| Structure | Share capital | Loan or share premium | Trust asset investment |
|---|---:|---:|---:|
| Share capital plus loan capital | 2 | 20,000 loan | 20,002 |
| Share capital issued at premium | 2 | 20,000 share premium | 20,002 |

""".strip()


_PAGE = re.compile(
    r"^### PDF page (\d+)\n.*?(?=^### PDF page |^## Footnotes$|^## Verified layout transcription$|\Z)",
    re.MULTILINE | re.DOTALL,
)
_MACHINE = "\n\n**Column view of the same page** (machine extracted, check ambiguous cells)\n\n"


def _annotate(text: str, checks: dict[int, str]) -> str:
    def annotate_page(match: re.Match[str]) -> str:
        n = int(match[1])
        page = match[0]
        marker = f"> **Editorial check · PDF p. {n}**"
        if marker in page:
            return page
        body, separator, grid = page.partition(_MACHINE)
        if checks is _APPENDIX_CHECKS and n in (67, 71, 80, 85) and separator:
            # These added views omit a subtotal, equity, beneficiary classes or
            # a financing alternative. Retain the full original page above.
            page = body
        if checks is _MANUAL_CHECKS and n == 196 and separator:
            # The highlighted initials in the PACED table were split from words.
            grid = re.sub(r"(?m)^(\|\s*[PACED]) (?=roportionate|ligned|omprehensive|mbedded|ynamic)", r"\1", grid)
            page = body + separator + grid
        if n not in checks:
            return page
        return page.rstrip() + f"\n\n{marker} {checks[n]}\n\n"

    return _PAGE.sub(annotate_page, text)


def enhance(name: str, text: str) -> str:
    """Annotate CLI35 manual and reference pages once, preserving the published text."""
    base = name.replace("\\", "/").rsplit("/", 1)[-1].lower()
    if re.match(r"course-manual-module-(?:0[1-9]|1[01])-", base):
        return _annotate(text, _MANUAL_CHECKS)
    if not re.match(r"appendix-[1-6]-", base):
        return text
    text = _annotate(text, _APPENDIX_CHECKS)
    if _MARKER in text:
        return text
    if base.startswith("appendix-4-") and "corporate-accounts" in base:
        layout = _APPENDIX_4
    elif base.startswith("appendix-5-") and "trust-accounts" in base:
        layout = _APPENDIX_5
    else:
        return text
    # The validator treats everything after this heading as endnotes.
    body, marker, notes = text.partition("\n## Footnotes\n")
    return body.rstrip() + "\n\n" + layout + "\n" + marker + notes


__all__ = ["enhance"]
