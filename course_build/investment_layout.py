"""High-value layout transcriptions for the Trustees' Duties corpus.

Docling can flatten a fraction, table, pay-off diagram or specimen into an
ambiguous reading order. Keep the source intact. Distinguish layout repairs
and arithmetic checks from discrepancies already printed in the PDFs.
``enhance`` is deterministic, idempotent and does not read or write files.

The page references below are the 1-based PDF page positions of the downloaded
2025 manual and appendix volume.  They are deliberately retained beside every
transcription so a reader can identify the original page.
"""

from __future__ import annotations

from pathlib import PurePath


_MARKER = "<!-- VERIFIED_LAYOUT_TRANSCRIPTIONS_V1 -->"


_INSERTS: dict[str, str] = {
    "course-manual-module-02-asset-allocation.md": r"""
## Verified layout transcriptions

The following formulae and tables preserve the mathematical and tabular layout
from the source page.  Use the stated convention and flag any unresolved ambiguity.

### Total return (Course Manual PDF p. 54)

\[
TR = \frac{CF_t + (P_e - P_b)}{P_b}\times 100
  = \frac{CF_t + PC}{P_b}\times 100
\]

Here (CF_t) is cash flow during the measuring period, (P_e) is the ending or
sale price, (P_b) is the purchase or beginning price, and (PC=P_e-P_b) is
the price change.  The source describes total return as income plus or minus
capital gain or loss, divided by the beginning price.

### Table 2.1 — four-year returns (Course Manual PDF p. 55)

| Year | Security A | Security B | Security C |
|---:|---:|---:|---:|
| 1 | 0% | 4% | 6% |
| 2 | 14% | 8% | 8% |
| 3 | 0% | 10% | 6% |
| 4 | 14% | 6% | 8% |
| Mean | 28 ÷ 4 = 7% | 28 ÷ 4 = 7% | 28 ÷ 4 = 7% |

The source uses the common mean of 7% to illustrate that the same expected
return can have different dispersion and therefore different risk.

### Table 2.2 — annual return summary (Course Manual PDF pp. 57–58)

| Asset class | Arithmetic mean (%) | Standard deviation (%) |
|---|---:|---:|
| S&P 500 Index | 12.81 | 20.71 |
| Small-cap stocks | 18.87 | 39.53 |
| AAA corporate bonds | 6.27 | 8.07 |
| Treasury bonds | 5.60 | 7.14 |
| Treasury Bills | 4.07 | 3.19 |

The source's illustration says the S&P 500 range within one standard deviation
is approximately +33.52% to −7.90% around a 12.81% mean.  It treats standard
deviation as a historical estimate of dispersion, not a guarantee of a future
return.

### Weighted portfolio return (Course Manual PDF p. 58)

For expected returns of 6%, 12% and 20%, with weights 0.50, 0.25 and 0.25,
respectively, the source calculates:

\[
(6\%\times0.50)+(12\%\times0.25)+(20\%\times0.25)=11\%.
\]

The source warns that portfolio risk is not obtained by simply taking the
weighted average of the individual standard deviations.

### Risk questionnaire (Course Manual PDF p. 60)

Section 4.2 points to Appendix 21. The questionnaire appears in Appendix 23
on Appendices PDF pp. 153–155. Appendix 21 contains transfer documents.

### Allocation examples (Course Manual PDF pp. 64–68)

The rows below aggregate the printed subcategories as percentages of the fund.
Each row totals 100%. On p. 66 the first two stock weights complete the income
example on p. 65. The balanced example begins under section 5.3.

| Example and PDF pages | Cash and money markets | Bonds | Stocks | Alternatives | Real estate | Real assets |
|---|---:|---:|---:|---:|---:|---:|
| Risk-averse · 64 | 30 | 45 | 25 | 0 | 0 | 0 |
| Income and liquidity · 65–66 | 10 | 55 | 35 | 0 | 0 | 0 |
| Balanced · 66 | 10 | 35 | 40 | 15 | 0 | 0 |
| Super-rich · 68 | 6 | 20 | 25 | 37 | 10 | 2 |

The balanced model includes 10% structured under bonds and a separate 10% in
index-linked structured products under alternatives. Count each holding once.

### Signed returns in the two question tables (Course Manual PDF p. 70)

| Annual total return | Year 1 | Year 2 | Year 3 | Year 4 | Year 5 |
|---|---:|---:|---:|---:|---:|
| Stock A · question 3 | 4% | 8% | −4% | 7% | 5% |
| Stock B · question 8 | 8% | −4% | 12% | −6% | 10% |
""",
    "course-manual-module-03-investing-in-cash-and-on-the-money-markets.md": r"""
## Verified layout transcriptions

### Treasury bill discount and yield (Course Manual PDF pp. 81–83)

- Page 81 uses a one-year bill priced at 97 per 100 face value. The discount
  is 3% of face value. Yield on the amount invested = (100 − 97) ÷ 97 × 100
  = 3.093% p.a. to three decimal places.
- Task 3B on p. 83 gives price per 100 = 100 − (k × n ÷ 360). Here n is
  days to maturity and k is the quoted discount in percentage points.
  The task also describes k as 100 less the ‘Asked’ price. Check the quote
  convention before converting. Use a supplied annual discount directly
  and keep it distinct from the annualised yield in the sixth column.

### Short-term ratings (Course Manual PDF p. 84)

The commercial paper passage refers to Appendix 3. The short-term securities
table is in Appendix 2, Appendices PDF p. 7. Appendix 3, p. 9 covers bonds.
""",
    "course-manual-module-04-bonds.md": r"""
## Verified layout transcriptions

### Bond prices and current yield (Course Manual PDF pp. 95–97)

The source quotes a secondary-market bond as a percentage of face value.  A
quote of 100 is par, 110 is a 10% premium, and 95 is a 5% discount.  Its
current annual yield is shown as:

\[
\text{Current yield} = \frac{\text{annual coupon}}{\text{secondary-market price}}\times100.
\]

For the source's 10% coupon example, a price of 100 gives 10% current yield.
A price of 80 gives (10\div80\times100=12.5\%).  Current yield excludes
the capital gain or loss recognised when the bond reaches face value at
maturity.

### Floating-rate coupons (Course Manual PDF p. 96)

**Arithmetic conflict.** The spread of 45 basis points adds 0.45 percentage
points to each rate. SONIA at 3.25% gives 3.70%. SOFR at 3.35% gives 3.80%,
although the page prints 3.7% for the US example.

### Yield to maturity (Course Manual PDF pp. 97–98)

Yield to maturity includes current income and the gain or loss at maturity.  In
the source's displayed notation:

\[
YTM = \frac{I + (M-P_o)/n}{(M+2P_o)/3}.
\]

Here (I) is annual interest, (M) is face value, (P_o) is current price
and (n) is years to maturity.  The source says the full calculation is based
on discounted cash flow and is not required to be calculated on the STEP
programme.  Preserve the source's convention if a question supplies a quoted
yield instead of asking for a new one.

### Accrued interest (Course Manual PDF pp. 102–103)

For a $100,000 bond with a 10% annual coupon paid semi-annually, the source's
five-month example gives accrued interest of $4,166.66.  The quoted clean price
excludes accrued interest.  The buyer's invoiced price is the clean price plus
accrued interest.

Footnote 70 on p. 102 uses $10,000 × 150 ÷ 360. The printed $4,166.66
truncates the result. Rounding to the nearest cent gives $4,166.67.
Page 103 separately addresses entitlement after the ex-dividend cut-off.

### Quote units and spreads (Course Manual PDF pp. 103–105, 111, 124)

Page 103 uses decimal quotes, so 98.75 on $10,000 face is $9,875. Page 111
also describes US government bond quotations in thirty-seconds. Use the
stated quotation convention. In Examples 4.1–4.3 the face amount changes from
$1,000 to $100,000. The quoted current yields use 10 per 100 face throughout,
giving 10%, 12.5% and 8% at prices of 100, 80 and 125 respectively.

A yield spread of 350 basis points is a difference of 3.50 percentage points.
""",
    "course-manual-module-05-stocks-and-shares.md": r"""
## Verified layout transcriptions

### Policy specimens (Course Manual PDF p. 157)

Section 6.2 cites Appendix 21. The two investment policy specimens are in
Appendices 22 and 22A, Appendices PDF pp. 145–147 and 149–151.

### Composite benchmark (Course Manual PDF p. 159)

The FTSE World, Ex US fell 5%. The printed intermediate multiplication
omits the minus sign, but the contribution and total retain it.
The 12-month benchmark is 0.50 × 10% + 0.25 × 15% + 0.25 × (−5%)
= 5.00% + 3.75% − 1.25% = 7.50%.

### Contribution table (Course Manual PDF pp. 160–161)

Note v uses portfolio weight (%) × relative performance (%) ÷ 100 for the
contribution in percentage points. The index weighting is a comparison
column. First Group gives 7.9 × 14.3 ÷ 100 ≈ +1.13 and Vodafone gives
5.5 × (−23.2) ÷ 100 ≈ −1.28.

**Source conflict.** The HBOS row actually prints 5.0, 1.7, 1915.3 and
+0.76. Using 5.0 × 1915.3 ÷ 100 gives +95.765 percentage points, which
cannot reconcile to +0.76. The intended relative performance is unresolved.
Do not silently replace it or use this row as a worked calculation.
""",
    "course-manual-module-06-derivatives-options.md": r"""
## Verified layout transcriptions

### Option terms and contract size (Course Manual PDF pp. 173–176)

An option has five standard terms: type (call or put), underlying security,
strike price, expiry date and premium.  A call gives a right to buy at the
strike price.  A put gives a right to sell at the strike price.  A US stock
option contract in the source's examples covers 100 shares.

| Market price | Strike | Expiry | Call premium | Put premium |
|---:|---:|---|---:|---:|
| 18.45 | 15.00 | January | 3.50 | 0.25 |
| 18.45 | 15.00 | February | 3.90 | 0.40 |
| 18.45 | 15.00 | April | 5.00 | 1.30 |
| 18.45 | 17.50 | January | 1.40 | 0.45 |
| 18.45 | 17.50 | February | 2.10 | 1.20 |
| 18.45 | 17.50 | April | 3.30 | 2.30 |
| 18.45 | 20.00 | January | 0.30 | 1.80 |
| 18.45 | 20.00 | February | 0.90 | 2.40 |
| 18.45 | 20.00 | April | 2.35 | 4.00 |
| 18.45 | 22.50 | January | 0.35 | 4.20 |
| 18.45 | 22.50 | February | 0.65 | 4.60 |

The displayed table is Table 6.1.  A premium is quoted per share, so a $3.50
premium on a 100-share contract costs $350.

### Intrinsic value and break-even (Course Manual PDF p. 177)

For a call, intrinsic value is (\max(P-K,0)).  For a put, it is
\(\max(K-P,0)\), where (P) is the underlying market price and (K) is
the strike.  The source's $18.45 market price, $17.50 strike and $2.10 call
premium produce an intrinsic value of $0.95 and a break-even price of
$19.60.  If the market price rises to $21, the intrinsic value is $3.50 and
the net profit is $1.40 per share, or $140 per 100-share contract, before
dealing costs.

The source describes premium as intrinsic value plus time value.  An option at
or out of the money has nil intrinsic value, never a negative intrinsic value.

### Exercise and sale before expiry (Course Manual PDF pp. 179–180)

This is the April $17.50 call bought for $3.30, distinct from the February
contract on p. 177. The 1 March underlying price is $24.00. For 100 shares,
ignoring dealing costs, exercise gives ($24.00 − $17.50 − $3.30) × 100 = $320
net. Selling the option gives ($7.65 − $3.30) × 100 = $435 net. The $115
difference is the remaining time value of $1.15 per share.
Footnote 105 on p. 180 calls it a March option. Page 179 gives 1 March as
the quotation date and April as the expiry of the $7.65 call.

### Cash-settled index options (Course Manual PDF pp. 182–184)

Use the specified currency per point and contract count. In Example 6.9
the FTSE call pays (9,100 − 9,000) × £10 = £1,000 gross per contract.
The example mentions multiplying the quoted premium by 100 but gives no
premium quote. Do not infer the net gain or change the £10 settlement rate.
In Example 6.10 the SPX put pays (6,050 − 6,000) × $100 = $5,000 gross.
The $13.50 premium costs $1,350, leaving $3,650 net per contract.

### UK quotation tables (Course Manual PDF p. 187)

Question 7 explicitly uses 1,000 shares per contract and prices in pence.
The October 185p strike call is quoted at 24p in the first table and 38p
in the second. Both tables print a market price of 190p. Check the expiry
heading again in the second table because the columns have rolled forward.
""",
    "course-manual-module-07-investment-funds.md": r"""
## Verified layout transcriptions

### Long/short equity and net asset value (Course Manual PDF pp. 215–216)

The fund starts with $1,000,000 of capital. Its $800,000 long and $700,000
short positions give 150% gross exposure and 10% net long exposure. The
proceeds of the short sale appear in assets and the obligation to return the
borrowed shares appears in liabilities. Footnotes 127–132 give the bases.

| One month later, USD | Assets | Liabilities |
|---|---:|---:|
| GM long at +10% and Ford owed at −10% | 880,000 | 630,000 |
| Short sale proceeds | 700,000 | |
| Uninvested cash | 200,000 | |
| Interest earned on 900,000 at 25 bp and paid on 700,000 at 26 bp | 2,250 | 1,820 |
| GM dividend received and Ford dividend reimbursed | 16,000 | 7,000 |
| Totals | 1,798,250 | 638,820 |

NAV = $1,798,250 − $638,820 = $1,159,430. The gain is $159,430 or 15.94%
to two decimal places, ignoring dealing costs and other expenses.

### Fund quotation columns and conflicting inputs (Course Manual PDF pp. 220–221)

| Question | Product | NAV | Market price |
|---|---|---:|---:|
| 11 | ABC open-ended fund | 36.48 | No price column |
| 12 | XYZ closed-ended fund | 44.26 | 42.81 |
| 14 | Investec ETF | 355.28 | 361.82 |

Question 12(a) names ABC even though the accompanying table and part (b)
name XYZ. Identify the fund before attributing an investment objective.

**Source conflict.** In question 18 the prose names GOOG and states short
sale proceeds of $8 million. The balance sheet names Exxon and shows proceeds
of $9 million. Both give a borrowing of $9 million. Identify the discrepancy
before using the opening NAV. Keep the alternative inputs separate.
""",
    "course-manual-module-08-structured-investment-products.md": r"""
## Verified layout transcriptions

### Manual examples and corresponding product types (Course Manual PDF pp. 235–245)

For index or share price changes use r = (final − initial) ÷ initial as a
decimal. The table shows total redemption as a multiple of denomination,
including returned capital. Check the observation period separately. The
Appendix 14 column identifies comparable structures only. Their terms differ.

| Manual example and PDF pages | Manual terms and arithmetic | Appendix 14 sheet |
|---|---|---|
| 8.1 · 235 | Protected tracker pays 1 + 0.80 × max(r, 0). A 50% rise gives 140%. | 1 |
| 8.2 · 236 | At or above 135% of initial before maturity, prior participation is lost and 104% is paid at maturity. Otherwise use 8.1. | 3 |
| 8.3 · 237 | Same barrier and rebate as 8.2, with early redemption at 104% on trigger. | 4 |
| 8.4 · 238 | Reverse convertible pays 1.06 + min(r, 0). A 20% fall gives 86%. | 6 |
| 8.5 · 239–240 | Any share trading at or below 70% of its issue level before maturity triggers immediate delivery of shares plus 10% coupon. Otherwise 110% at maturity. | 7 |
| 8.6 · 241–242 | At or below 75% of initial at maturity pay 1 + r. Otherwise pay max(1.15, 1 + 0.80 × r). | 8 |
| 8.7 · 243–244 | At or below 80% of initial at maturity pay 1.20 + r. Above that level protect capital against falls and cap gains at 30%. | 9 |
| 8.8 · 245 | Losses pass through in full. Gains are doubled up to 7%. A 3% rise gives 106% and a 10% rise gives 107%. | 10 |

**Source conflicts and cross-references**

- Page 236 cites sheet 2, a capped tracker. Sheet 3 has the shark note
  structure. Page 242 cites sheet 6, a reverse convertible. Sheet 8 has
  the bonus tracker structure. Keep the manual figures when asked about
  the manual example.
- Page 237 says “135% above” but incorporates the 135% barrier on p. 236,
  equivalent to a rise of 35%. Identify this conflict if it affects the result.
- Page 239 lists UBS, while p. 240 uses Credit Suisse. The shared Nestlé
  illustration delivers CHF 1,000 ÷ CHF 200 = 5 shares. At CHF 100 each,
  their CHF 500 value plus CHF 100 coupon leaves a 40% loss.
- Page 243 prints “down 255%”. Page 244 gives 95% redemption and a fall
  five points beyond the 20% buffer. The formula implies a 25% fall
  (100% + 20% − 25% = 95%). Deducting only the excess 5% after adding
  the buffer, as the parenthesis on p. 244 suggests, would give 115%.
""",
    "course-manual-module-09-private-equity.md": r"""
## Verified layout transcriptions

### Market shares and fee bases (Course Manual PDF pp. 251, 262)

The geographical percentages on p. 251 total 60 + 12 + 11 + 8 + 4 = 95%.
The unallocated five percentage points are unresolved. Preserve the figures
as printed if the regional breakdown matters.

Page 262 illustrates annual management fees on $1 billion of assets at
1–2%, giving $10–20 million. Its typical carried interest is 20% of realised
profit after capital is returned, with an additional hurdle only in some
cases. Check the actual agreement for the specific fee base and timing.
""",
    "course-manual-module-11-real-estate.md": r"""
## Verified layout transcriptions

### Property total return (Course Manual PDF pp. 314–315)

The result in Example 11.1 resolves the grouping of the printed fraction.
Use net rental income after expenses and the signed change in value for
the same period. Multiply the whole return by 100 to express a percentage.

TR (%) = 100 × [net income + (ending value − beginning value)] ÷ beginning value

100 × [$50,000 + ($1,100,000 − $1,000,000)] ÷ $1,000,000 = 15% p.a.
This comprises 5% net income and 10% capital appreciation.
""",
    "course-manual-module-12-moveable-chattels.md": r"""
## Verified layout transcriptions

### Chattel transfer specimens (Course Manual PDF p. 322)

Section 1.1 cites Appendix 20, the trust administration agreement. The deed
of gift and the short bill of sale incorporating its provisions are in
Appendix 21, Appendices PDF pp. 143–144. Check footnote 202 on p. 322 for
the registration issue and its stated jurisdiction and bankruptcy context.
""",
    "appendix-1-genograms.md": r"""
## Verified layout transcriptions

### Family connections (Appendices PDF pp. 5–6)

The diagram on p. 5 shows twins branching from a shared stem and dotted
links for adoptive or foster children. On p. 6 crossed symbols show the
deceased founders, green fill indicates work in the business and 25 means
25% ownership. An unfilled spouse symbol is separate from a descendant.

| G2 branch in birth order | G3 children | G3 working in business | G4 descendants |
|---|---:|---:|---:|
| John | 2 | 1 | 2 |
| Anne (Ann in prose) | 2 | 0 | 2 |
| Jean | 2 | 1 | 0 |
| Tom | 4 | 2 | 1 |
""",
    "appendix-2-credit-ratings-money-market-securities.md": r"""
## Verified layout transcriptions

### Money-market credit ratings (Appendices PDF p. 7)

| Capacity / risk description | S&P | Moody's | Fitch |
|---|---|---|---|
| Very strong capacity to pay | A-1 | Prime-1 (P-1) | F1 |
| Strong capacity to pay | A-2 | Prime-2 (P-2) | F2 |
| Adequate capacity to pay | A-3 | Prime-3 (P-3) | F3 |
| Non-investment grade; ability doubtful and significant default risk | B, C | Not-prime | B, C |
| In default | D | | D |

The Moody's default cell is blank in the PDF. Only S&P and Fitch show D
in this row. Do not fill the gap from the separate bond table.
""",
    "appendix-3-credit-ratings-bonds.md": r"""
## Verified layout transcriptions

### Bond credit ratings (Appendices PDF p. 9)

| Credit-quality description | Moody's | S&P | Fitch |
|---|---|---|---|
| Highest credit quality | Aaa | AAA | AAA |
| Very high credit quality | Aa1 / Aa2 / Aa3 | AA+ / AA / AA− | AA+ / AA / AA− |
| High credit quality, more vulnerable to economic change | A1 / A2 / A3 | A+ / A / A− | A+ / A / A− |
| Adequate for now, more likely impaired if conditions worsen | Baa1 / Baa2 / Baa3 | BBB+ / BBB / BBB− | BBB+ / BBB / BBB− |
| Below investment grade; higher probability of missed commitments | Ba1 / Ba2 / Ba3 | BB+ / BB / BB− | BB+ / BB / BB− |
| Significant credit risk, currently able to meet obligations | B1 / B2 / B3 | B+ / B / B− | B+ / B / B− |
| High default risk; default imminent or extremely speculative | Caa1 / Caa2 / Caa3 | CCC / CC / C | CCC / CC / C |
| In default | C | D | D |

The source presents ratings as an agency opinion about risk and payment
capacity.  A rating is not a promise that the issuer will pay.
""",
    "appendix-5-the-top-10-stock-exchanges-2020.md": r"""
## Verified layout transcriptions

### Exchange comparisons (Appendices PDF pp. 15–16)

The first table is for 2020 and uses USD billions for both columns. The
second starts on p. 15 and continues on p. 16. Its 2025 market caps are
in USD trillions and trading volumes in USD billions.

**Source alignment warning.** In 2020 rows 6 and 7 and 2025 row 8, numbers
start under City and the final cell is empty in the PDF. The numeric pairs
are 3,936 and 182 (Hong Kong), 3927 and 174 (Euronext), and 4.06 and 182
(Hong Kong, 2025). Reading them as capitalisation and volume is inferred
from the surrounding rows. Toronto's 2020 capitalisation prints as “2.056”.
Flag the ambiguity if the answer depends on these figures.
""",
    "appendix-6-financial-data-wall-street-journal-financial-times.md": r"""
## Verified layout transcriptions

### Dividend yield and quote units (Appendices PDF pp. 19–20)

**Source conflict.** Page 19 defines YLD% as the dividend as a percentage
of price, then reverses the division in its next sentence. Applying the
definition to the Exxon row gives annual DIV ÷ LAST × 100 = 2.35 ÷ 125.85
× 100 ≈ 1.87%. The table actually prints 2.12%. Distinguish a request to
read the quoted field from a request to calculate yield. The discrepancy
is unresolved. Page 20 quotes London prices in pence, so 453.25p = £4.5325.
""",
    "appendix-8-share-dealing-systems.md": r"""
## Verified layout transcriptions

### Market orders, limits and market-maker quotes (Appendices PDF pp. 26–27)

In the opening row on p. 26, 500 is the buy quantity and 400 the sell
quantity, both at market price. The illustrated £1.53 equilibrium count
excludes both market orders. Buyers at 153 or higher total
200 + 250 + 500 + 750 = 1,700. Sellers at 153 or lower total
250 + 400 + 500 + 600 = 1,750. The prose uses “offer” for those buyers
and “bid” for those sellers. Check the side and price limit in the table.

Page 27 lists dealer bid, bid quantity in thousands, offer and offer
quantity in thousands. BARC bids 600p and offers 603p for 50,000 shares
on each side. The investor selling 10,000 receives the bid of £6 per share.
""",
    "appendix-10-specimen-investment-management-agreement.md": r"""
## Verified layout transcriptions

### Notices and attachments (Appendices PDF pp. 39, 42–44)

The two address and fax blocks on p. 42 belong to clause 13.3, first the
Fund and then the Investment Manager. Clause 13.4 follows both blocks.
Clause 9.1 refers to fee particulars in Appendix A and clause 13.4 to
authorised persons in Appendix B. Neither attachment is supplied in this
specimen. Keep the references and flag the missing particulars. The two
execution blocks on p. 44 are for the Fund and the Investment Manager,
each with a signature line, name and title.
""",
    "appendix-12-specimen-offering-memorandum-for-sophisticated-investor-fund.md": r"""
## Verified layout transcriptions

### Offer and subscription (Appendices PDF pp. 51–52, 66, 79–84)

- Page 51 qualifies the executive summary by the detailed terms and related
  documents. Section 3.4 prints $[100,000] per share. Section 8.4 and Second
  Schedule §2.1 both print [US $1,000]. These are specimen prices. The
  $500,000 initial minimum is a separate amount. Only §3.4 mentions the
  directors' discretion to vary it subject to a $100,000 floor.
- The displaced First Schedule heading belongs at the top of p. 79. The
  application continues to the investor signature on p. 80. The Second
  Schedule runs from p. 81 to the company and investor signatures on p. 84.

### Redemption (Appendices PDF pp. 52–53, 67–69, 82, 85)

- Section 9.1 refers to calendar quarters but names January, April, July
  and October, as does §3.5. Check suspension and directors' consent to
  another date. Section 9.2 sets a $100,000 minimum transaction and a
  $500,000 residual holding for partial redemptions.
- **Notice conflict.** Sections 3.5 and 9.4 require at least 90 days' notice.
  Second Schedule §2.3 says [30] days and the Third Schedule says 30 days.
  Both refer back to the memorandum. Section 9.4 defers late requests,
  requires the number of shares and all registered shareholders' signatures.
  The form also offers a cash amount and warrants beneficial ownership.
  Verify that the signatory can give that warranty.
- Section 9.3 measures the fee from the investment being redeemed. It
  charges 2% before the first anniversary and 1% after it until the second,
  leaving the first anniversary itself unspecified. From the second
  anniversary the fee is nil. Section 3.5 and the Third Schedule refer to
  the initial investment. For later purchases these dates can differ.

### Exposure and fees (Appendices PDF pp. 53–54, 71–73)

- Section 5.3.1 describes gross position using longs **or** shorts. Check
  that wording before applying the sum used for gross exposure in the
  manual. Gross and net limits are placeholders. The 200% of NAV leverage
  limit in §5.3.3 covers borrowings and short liabilities together.
- Section 12.2.1 charges 0.5% of fund NAV on the last business day of each
  quarter in arrears (2% p.a.), pro-rated for the first partial quarter.
  The 20% performance fee on capital appreciation is subject to a high-water
  mark, the higher of subscription price per share and the highest previous
  year-end NAV per share. Check redemption and termination under §12.2.2.
- Compare §3.9's $50,000 cap and 12-month amortisation with §12.6's
  [$100,000] organisational estimate and first accounting period, and
  the separate operational expenses in §12.7. Do not use the estimate as a cap.
""",
    "appendix-14-structured-products.md": r"""
## Verified layout transcriptions

### Reading the term-sheet fractions (Appendices PDF pp. 92–110)

Let r = (final index − initial index) ÷ initial index as a decimal. For
cash redemption, multiply the factor below by denomination and the number
of instruments. A diagram's vertical axis shows profit or loss, so a 12%
gain corresponds to 112% redemption at par. The diagrams at the top of
pp. 101, 103 and 108 belong to examples 6, 7 and 9 respectively.

| Example and PDF page | Redemption mechanics | Check |
|---|---|---|
| 1 · 92 | 1 + 0.80 × max(r, 0) | 80% participation with full capital protection. |
| 2 · 93 | 1 + min(max(r, 0), 0.20) | Full participation in gains up to the 20% cap. |
| 3 · 94–95 | Trading at or above 132% on an observed exchange business day triggers knock-out. Pay 1.075 on the redemption date. Otherwise use 1 + max(r, 0). | A 20% final rise gives 120% only if there was no earlier knock-out. |
| 4 · 96–97 | Same 132% knock-out and 7.5% rebate, with auto-call. Pay 1.075 ten business days after an early trigger. | Without knock-out use 1 + max(r, 0) at scheduled redemption. |
| 5 · 97–98 | 0.95 + 0.80 × max(r, 0) | At −10%, +10% and +20% the exercise gives 95%, 103% and 111%. |
| 6 · 99–100 | 1.12 + min(r, 0) | A 10% fall gives 102%. A 20% fall gives 92%. |
| 7 · 101–102 | Any observed business-day close at or below 70% of that stock's pricing-date value triggers knock-in. Without knock-in, 1.12. | Early settlement ten business days after knock-in gives the 12% coupon plus shares of the triggering stock. In the Nestlé example, CHF 1,000 ÷ CHF 200 = 5 shares. |
| 8 · 103–105 | If the final close is at or below 80% of initial, use 1 + r. Otherwise use the greater of 1.12 and 1 + 0.80 × r. | The exercise gives 112% at −10%, 70% at −30%, 112% at +10% and 124% at +30%. |
| 9 · 106–108 | A final close at or below 85% of initial triggers the disputed downside branch below. A lesser fall returns 100%. Gains are capped at 15%. | An interim 30% fall followed by a final 10% fall gives 100%. A 30% rise gives 115%. |
| 10 · 108–110 | For a fall pay 1 + r. For a rise pay 1 + min(2 × r, 0.20). | A 20% fall gives 80%. Rises of 5% and 15% give 110% and 120%. Page 109's 130% is before the cap applied on p. 110. |

**Example 6 sign conflict (pp. 99–100).** Exercise 4 prints final minus
initial inside a subtraction. The term sheet and numerical working deduct
the fall, giving 1.12 − (3520 − 2816) ÷ 3520 = 0.92, or 92%.

**Example 9 source conflict (pp. 106–108).** Page 106 adds a 15 percentage
point buffer after breach. At −30% this gives 1.15 + r = 85%. The worked
example on p. 107 omits the buffer and gives 1 + r = 70%, consistent with
the loss branch on the p. 108 diagram. State which reading is requested.
If the question does not settle the conflict, show both and flag the gap.

**Observation and currency checks.** Sheets 3, 4 and 7 describe observation
through the final valuation date but use “before” in the redemption clauses.
Flag a trigger first occurring on that date. Sheets 3 and 4 print both 132%
and level 4647, while 1.32 × 3520 = 4646.4. Sheet 5 states euros for currency
and cash settlement but prints $1,000 as denomination. Distinguish percentage
redemption from any unresolved cash currency.
""",
    "appendix-15-largest-private-equity-firms-by-capital-raised-2020.md": r"""
## Verified layout transcriptions

### Five-year fundraising in $ millions (Appendices PDF pp. 111–112)

Page 111 lists 20 firms for 2020. Page 112 is a separate 2025 table.
It shows ten rows through Hg Capital and then “20. Bain Capital” with
37,105. The intervening ranks are absent. Do not infer rank 11 from
the physical position of the Bain Capital row.
""",
    "appendix-16-limited-partnership-agreement.md": r"""
## Verified layout transcriptions

### Authority and drawdowns (Appendices PDF pp. 113, 116, 118–120)

Page 116 contains clause 2 on establishment and registration. Compare
clause 2.2 with the delegation power in clause 10.2. The contents attribute
clause 11 to the manager, but the operative heading and text name the GP.
Clause 11.4 empowers the GP to issue Drawdown Notices. Clause 9 covers
contributions. Neither supplies a complete drawdown procedure. Clause
12.1(a) cites an absent clause 10.5. Check clause 10.4 for replacement.

### Participation and votes (Appendices PDF pp. 115–116, 122, 124)

Ordinary Consent requires more than 50% of Total Participations and
Special Consent at least 75%. Both require written consent. Total
Participations aggregate the limited partners' capital contributions.
At a quorate meeting, clause 18.7 requires approval by limited partners
present in person or by proxy representing at least 50%, plus any further
approval the particular action requires. Check clause 16.2 for GP removal.

### Fees (Appendices PDF pp. 115–116, 121)

- Under clause 13.2 the partnership pays the GP 0.5% of each limited
  partner's quarter-end capital account NAV (2% p.a.) within 14 days
  after period end. Check first and final period adjustments.
- Under clause 13.3 the 20% performance fee is payable within 14 days of
  disposal and before any distribution of Capital Proceeds. For Capital
  Gain deduct allowable disposal expenses and acquisition cost. Check the
  allocation to each account under clause 14. On termination the alternative
  base is the excess of each limited partner's capital account plus
  distributions over that partner's contributions.

### Execution (Appendices PDF p. 128)

The corporate party executes through its director in the presence of its
secretary. The individual executes in the presence of a witness.
""",
    "appendix-17-introduction-to-ratio-analysis.md": r"""
## Verified layout transcriptions

### Ratio inputs and arithmetic checks (Appendices PDF pp. 131–134)

These checks apply the appendix's conventions. The figures use dollars.

| Page | Measure | Inputs and result |
|---|---|---|
| 131 | Quick liquidity | Example 3 uses 60,000 cash ÷ 120,000 current liabilities = 0.5. It excludes both receivables and inventory. Current assets total 180,000, giving a current ratio of 1.5. |
| 131 | Long-term debt to equity | (50,000 bank loan + 100,000 bonds) ÷ 600,000 equity = 0.25. Exclude the 25,000 short-term notes. |
| 132 | Return on total assets | 150,000 operating profit ÷ 1,000,000 total assets × 100 = 15%. The alternative net-assets base here deducts current liabilities only. |
| 132–133 | Return on equity | Equity = 1,000,000 − 100,000 − 400,000 = 500,000. The printed formula uses operating profit before interest and tax, giving 150,000 ÷ 500,000 × 100 = 30%. |
| 133 | Operating margin | 150,000 ÷ 2,000,000 × 100 = 7.5%. |
| 134 | Earnings per share | Example 7 uses post-tax net profit available to ordinary shareholders, 105,000 ÷ 400,000 = $0.2625 per share. |

Page 132 refers to Example 7 for net assets. Example 7 on p. 134 actually
illustrates earnings per share. Do not transfer its profit into Example 5.
""",
    "appendix-18-an-introduction-to-the-contents-and-layout-of-a-companys.md": r"""
## Verified layout transcriptions

### XYZ Inc. statement totals (Appendices PDF pp. 136–138)

Page 136 labels the balance sheet in $000s. Current assets of 690 plus
fixed assets of 3,020 equal total assets of 3,710. Current liabilities of
650 plus long-term liabilities of 720 and equity of 2,340 also equal 3,710.
The equity subtotal includes accumulated retained earnings of 1,290.

Page 138 gives the 12-month income statement without a separate unit label.
Sales of 2,880 less cost of goods sold of 1,020 give gross profit of 1,860.
Deduct expenses of 1,020 for operating profit of 840. Deduct interest of
110 and tax of 320 for net profit of 410. Deduct dividends of 35 for the
year's retained earnings of 375. Page 137's sole-trader example is separate.
""",
    "appendix-21-deed-of-gift.md": r"""
## Verified layout transcriptions

### Deed schedule and bill of sale (Appendices PDF pp. 143–144)

**Restored reading order.** The deed on p. 143 has recitals A–C, clauses
1–4 and an abbreviated execution ending. Its Schedule, “Description of the
Property”, is at the top of p. 144. A distinct short form follows in this order.

1. BILL OF SALE
2. DATE
3. PARTIES — transferor's name and address, then transferee's name and address
4. RECITALS — “As above in Deed of Gift”
5. THIS BILL OF SALE WITNESSES — “Operative provisions same as Deed of Gift, above.”
6. “IN WITNESS, etc.”

Page 144 incorporates the deed by reference. It supplies no expanded
execution block. Page 143 clause 1 acknowledges valuable consideration
while clause 3(a) refers to transfer as a gift. Preserve the printed
distinction and flag any conflict with the transaction facts.
""",
    "appendix-22-investment-policy-statement.md": r"""
## Verified layout transcriptions

### Clause 3.2 and Exhibit A (Appendices PDF pp. 145–147)

The text beginning “allocation at the end” is at the **top** of p. 146,
immediately before section 4. The extraction displaces it below DATED SIGNED.
The complete clause reads

> 3.2 The Investment Manager shall report to the Trustee at the end of each quarter in accordance with paragraph 7 hereof, and shall confirm that the actual allocation at the end of each quarter is within an allowable range of 10% of the stated weighting and shall compare actual investment performance with the applicable benchmark.

Keep “10% of the stated weighting” distinct from ten percentage points.
Paragraph 7.1 gives the reporting day. DATED and SIGNED follow paragraph
7.3. Exhibit A follows on p. 147. The ten weighting cells print “1_%”.
Treat incomplete weights as blanks until the facts supply an allocation.
""",
    "appendix-23-risk-profile-questionnaire.md": r"""
## Verified layout transcriptions

### Missing probabilities (Appendices PDF pp. 153–155)

On p. 154, question 5(c) specifies 25% and 50%, and question 6(c)
specifies 50% and 25%. Each pair covers only 75% of outcomes. The remaining
25% is unspecified. The questionnaire supplies no scoring key. Preserve the
choices without filling the missing probabilities or assigning a numeric score.
""",
}


def _key(name: str) -> str:
    return PurePath(name).name.lower()


def enhance(name: str, text: str) -> str:
    """Append the source-bound layout block for ``name`` once.

    Unknown files are returned byte-for-byte unchanged.  ``name`` may be a
    basename or an absolute/relative path.  The function deliberately does not
    infer a formula from arbitrary content, because that would make a table
    repair hard to audit.
    """

    if _MARKER in text:
        return text
    insert = _INSERTS.get(_key(name))
    if insert is None:
        return text
    block = f"\n{_MARKER}\n{insert.strip()}\n"
    # Keep footnotes last so the extra table does not interrupt a module's
    # source-citation section.
    marker = "\n## Footnotes\n"
    if marker in text:
        before, after = text.split(marker, 1)
        return before.rstrip() + block + marker + after
    return text.rstrip() + block


def targeted_files() -> tuple[str, ...]:
    """Return the exact files receiving a layout transcription."""

    return tuple(_INSERTS)


if __name__ == "__main__":
    # A dependency-free smoke check for maintainers.
    sample = enhance("Course-Manual-Module-02-Asset-allocation.md", "# sample")
    assert _MARKER in sample and enhance("unknown.md", "x") == "x"
    assert enhance("Course-Manual-Module-02-Asset-allocation.md", sample) == sample
    print(f"verified layout blocks: {len(_INSERTS)}")
