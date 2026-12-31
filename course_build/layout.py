"""Project the full split corpus onto the flat V2 Markdown source layout."""
from collections import Counter
import re

from . import investment_layout, tax_layout
from .catalog import MODULES
from .convert import load_docling,normal
from .sources import require

RATIOS = """
## Ratio formulae with the fraction bars restored

| PDF page | Measure | Calculation |
|---|---|---|
| 130 | Current ratio | Current assets ÷ current liabilities |
| 131 | Quick liquidity ratio | Liquid assets ÷ current liabilities |
| 131 | Debt to equity | Long-term debt ÷ shareholders’ equity |
| 132 | Return on assets | 100 × operating profit before interest and tax ÷ assets |
| 133 | Return on equity | 100 × operating profit ÷ shareholders’ equity |
| 133 | Profit margin | 100 × operating profit ÷ total revenue from sales |
| 134 | Earnings per share | Net profit available to ordinary shareholders ÷ issued shares |
"""

PAGE_NOTES = {
    ("CLI34","Course Manual",99): "Graph 4.1 plots interest rate against time (3 to 48 months). The positive yield curve rises as the lending period increases.",
    ("CLI34","Course Manual",107): "Graph 4.2 shows the pull to redemption. Over the 20-year period a premium price falls and a discounted price rises towards the same $100 par value at redemption.",
    ("CLI34","Course Manual",178): "Graph 6.2 compares share prices through time. Wider fluctuations around a similar mean indicate greater volatility and higher risk to the option writer. The graph does not supply a numerical price series.",
    ("CLI34","Course Manual",228): "Restored fraction for this capital-protected example: gain = $100,000 × 0.70 × ((5,400 − 3,600) ÷ 3,600) = $35,000. Redemption including capital = $135,000.",
    ("CLI34","Appendices",6): "The four G2 siblings each own 25% and work in the business. Of ten G3 cousins, four work in the business. The text does not reproduce each family connection in the diagram.",
}


def table_views(md, page):
    """Only add layout support where the standard conversion lost its columns."""
    if "|---" in page:
        return ""
    kept=[]
    for grid in re.findall(r"(?m)(?:^\|[^\n]+\|[ \t]*(?:\n|$)){3,}",md):
        if "|---" not in grid:
            continue
        # Never bring in a value from a neighbouring page via a merged Docling table.
        numeric = lambda text: Counter(re.findall(r"\d+",text))
        if numeric(grid)-numeric(page):
            continue
        kept.append(normal(grid.strip()))
    if not kept:
        return ""
    return "\n\n**Column view of the same page** (machine extracted, check ambiguous cells)\n\n"+"\n\n".join(kept)


def flatten(code, inputs, files):
    index = files.pop("Content.md")
    # Preserve every syllabus page in the same single file as Company Law.
    syllabus = inputs["Syllabus"][0]
    starts = {s[1]:f"## Module {i} — {s[2]}" for i,s in enumerate(MODULES[code],1)}
    parts = [files["Syllabus.md"].splitlines()[0]]
    for n,body in syllabus.items():
        if n in starts:
            parts.append(starts[n])
        parts.extend([f"### Syllabus PDF page {n}",body])
    files["Syllabus.md"]="\n\n".join(parts)+"\n"
    for n in range(1,len(starts)+1):
        name=f"Syllabus-Module-{n:02}.md"
        files.pop(name)
        index=index.replace(f"Syllabus: `{name}`",f"Syllabus: `Syllabus.md` · Module {n}")
    index=index.replace("Check linked layouts for figures, symbols and column alignment.",
                        "Use the embedded tables and formula transcriptions. If the layout is ambiguous, state the gap.")
    index=index.replace("for the outcome index","for module outcomes")
    pages={role:load_docling(code,role,len(inputs[role][0])) for role in ("Course Manual","Appendices")}
    for name,body in list(files.items()):
        role="Appendices" if name.startswith("Appendix-") else "Course Manual"
        def replace_image(match):
            n=match[1]
            text=inputs[role][0][int(n)]
            note=PAGE_NOTES.get((code,role,int(n)))
            return table_views(pages[role][n],text) + ("\n\n> Layout note — "+note if note else "")
        body=re.sub(r"\n\n\[Check original page layout, PDF p\. (\d+)\]\(figures/[^)]+\)",replace_image,body)
        if code=="CLI34" and name.startswith("Appendix-17-"):
            body+=RATIOS
        if code=="CLI34":
            body=investment_layout.enhance(name,body)
        else:
            body=tax_layout.enhance(name,body)
        files[name]=body
    if code=="CLI34":
        # The introductory chapter has its own substantive pages and notes.
        # Keep it distinct within the first manual file, before the module proper.
        first, = [k for k in files if k.startswith("Course-Manual-Module-01-")]
        intro,notes=files.pop("Course-Manual-Introduction.md").split("\n## Footnotes\n")
        body,main_notes=files[first].split("\n## Footnotes\n")
        files[first]=(intro.rstrip()+"\n\n"+body.rstrip()+"\n\n## Footnotes\n"+notes+main_notes)
        index=index.replace("Introduction: `Course-Manual-Introduction.md`",
                            f"Introduction: opening chapter in `{first}` (PDF pp. 5–18)")
    for body in [index,*files.values()]:
        require(not re.search(r"figures/|Syllabus-Module-|Course-Manual-Introduction\.md|Check original page layout",body),
                "stale source path in answer package")
    return index
