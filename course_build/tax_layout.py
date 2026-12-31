"""Faithful text fallbacks for Tax/AML accounting tables.

The separate corpus retains the original page renderings.  This helper is
used by the package builder when a consumer needs a searchable Markdown fallback and
the Docling text has flattened a table.  The transcriptions are limited to Appendix 4
and Appendix 5.  They do not include the worked FATCA/CRS solution appendices.

``enhance(filename, text)`` is idempotent.  It returns ``text`` unchanged for every
other source, or when the relevant fallback is already present.  Every inserted block
identifies the PDF page that was checked and says that the original layout remains the
authority for alignment and signs.
"""

from __future__ import annotations

import re


_MARKER = "## Verified layout transcription"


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


def enhance(name: str, text: str) -> str:
    """Add a verified searchable fallback for the specified reference appendix.

    ``name`` may be a full path or a basename.  No other source is changed.  The
    check is intentionally conservative so a future edition with a different title
    is left untouched until its tables are reviewed.
    """

    if _MARKER in text:
        return text
    base = name.replace("\\", "/").rsplit("/", 1)[-1].lower()
    if base.startswith("appendix-4-") and "corporate-accounts" in base:
        return text.rstrip() + "\n\n" + _APPENDIX_4 + "\n"
    if base.startswith("appendix-5-") and "trust-accounts" in base:
        return text.rstrip() + "\n\n" + _APPENDIX_5 + "\n"
    return text


__all__ = ["enhance"]
