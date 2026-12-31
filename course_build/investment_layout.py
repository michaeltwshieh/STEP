"""High-value layout transcriptions for the Trustees' Duties corpus.

Docling is useful for searchable prose, but it can flatten a fraction, table or
pay-off diagram into an ambiguous reading order.  This module contains only
small, source-bound transcriptions for the formulas and tables most likely to
be used in a calculation.  ``enhance`` is deterministic and idempotent.  It
does not read or write files, and it never changes the source-page image links.

The page references below are the 1-based PDF page positions of the downloaded
2025 manual and appendix volume.  They are deliberately retained beside every
transcription so a reader can check the original page image.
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

### Table 2.2 — annual return summary (Course Manual PDF p. 57)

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

### Yield to maturity (Course Manual PDF p. 97)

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
| In default | D | D | D |

The rating labels are a table supplied for the money-market securities appendix.
They do not by themselves guarantee repayment.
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
    "appendix-14-structured-products.md": r"""
## Verified layout transcriptions

### Reading the term-sheet fractions (Appendices PDF pp. 92–105)

Let r = (final index − initial index) ÷ initial index. The following amounts are multiples of denomination before multiplying by the amount invested. Apply the exact observation dates, barriers and issuer conditions from the corresponding term sheet.

| Example and PDF page | Redemption mechanics | Check |
|---|---|---|
| 1 · 92 | 1 + 0.80 × max(r, 0) | 80% participation with full capital protection. |
| 2 · 93 | 1 + min(max(r, 0), 0.20) | Full participation in gains up to the 20% cap. |
| 3 · 94–95 | Knock-out at the specified 132% barrier gives 1.075. Otherwise use 1 + max(r, 0). | With a 20% rise and no knock-out, redemption is 120% of denomination. After knock-out it is 107.5%. |
| 5 · 97–98 | 0.95 + 0.80 × max(r, 0) | At −10%, +10% and +20% the exercise gives 95%, 103% and 111%. |
| 6 · 99–100 | 1.12 + min(r, 0) | A 10% fall gives 102%. A 20% fall gives 92%. |
| 7 · 101–102 | Without knock-in, 1.12. With knock-in, apply the coupon and the physical delivery terms. | Shares delivered = denomination ÷ share value on the pricing date, subject to the specified terms. |
| 8 · 103–105 | If the barrier is breached, use 1 + r. Otherwise use the greater of 1.12 and 1 + 0.80 × r. | The exercise gives 112% at −10%, 70% at −30%, 112% at +10% and 124% at +30%. |

These are algebraic readings of the specified examples. They do not replace the individual instrument conditions.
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
