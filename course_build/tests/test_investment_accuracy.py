"""Source-specific safeguards for the CLI34 layout transcriptions."""
import re
import unittest
from decimal import Decimal
from pathlib import Path

from course_build.investment_layout import enhance, targeted_files

BOT = Path(__file__).resolve().parents[2] / "KnowledgeBase" / "Trustees-Duties-Exam-Bot-Routing-v2-Test"
ROUTES = Path(__file__).resolve().parents[1] / "routes" / "CLI34.md"


def transcription(prefix):
    name, = [n for n in targeted_files() if n.startswith(prefix)]
    return enhance(name, "")


def source_page(prefix, number):
    """Use the original page, excluding all generated transcription blocks."""
    path, = [p for p in BOT.glob("*.md") if p.name.lower().startswith(prefix)]
    source = path.read_text(encoding="utf-8").partition("<!-- VERIFIED_LAYOUT_")[0]
    page = source.split(f"### PDF page {number}\n", 1)[1].partition("### PDF page ")[0]
    return " ".join(page.split())


class InvestmentAccuracyTests(unittest.TestCase):
    def test_targets_exist_and_supplements_preserve_source_and_notes(self):
        names = {p.name.lower(): p for p in BOT.glob("*.md")}
        source = "# Source\n\n### PDF page 1\n\nNegative −5% [1]"
        notes = "\n## Footnotes\n\n1. Original note.\n"
        for name in targeted_files():
            with self.subTest(name=name):
                self.assertIn(name, names)
                result = enhance(names[name], source + notes)
                self.assertTrue(result.startswith(source))
                self.assertTrue(result.endswith(notes))
                self.assertEqual(result.count("## Verified layout transcriptions"), 1)
                self.assertEqual(enhance(name, result), result)
        self.assertEqual(enhance("unknown.md", source), source)

    def test_heading_page_references_belong_to_target(self):
        paths = {p.name.lower(): p for p in BOT.glob("*.md")}
        for name in targeted_files():
            with self.subTest(name=name):
                text = paths[name].read_text(encoding="utf-8")
                pages = set(re.findall(r"(?m)^### PDF page (\d+)$", text))
                role = "Appendices" if name.startswith("appendix-") else "Course Manual"
                headings = re.findall(r"(?m)^### (.+)$", enhance(name, ""))
                self.assertTrue(headings)
                for heading in headings:
                    ref = re.search(rf"\({role} PDF pp?\. ([\d–, ]+)\)$", heading)
                    self.assertIsNotNone(ref, heading)
                    self.assertTrue(set(re.findall(r"\d+", ref[1])) <= pages, heading)

    def test_default_rows_respect_agency_order_and_empty_cells(self):
        for appendix, expected in ((2, ["D", "", "D"]), (3, ["C", "D", "D"])):
            body = transcription(f"appendix-{appendix}-")
            row, = [line for line in body.splitlines() if line.startswith("| In default |")]
            self.assertEqual([cell.strip() for cell in row.split("|")[2:-1]], expected)

    def test_signs_weights_and_unreconciled_figure(self):
        asset = transcription("course-manual-module-02-")
        rows = re.findall(r"(?m)^\| [^|\n]+ · 6\d[–\d]* \|([ \d|]+)$", asset)
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertEqual(sum(map(int, re.findall(r"\d+", row))), 100)
        self.assertIn("8% | −4% | 12% | −6% | 10%", asset)
        stocks = transcription("course-manual-module-05-")
        self.assertIn("0.25 × (−5%)", stocks)
        self.assertIn("− 1.25% = 7.50%", stocks)
        for figure in ("1915.3", "+0.76", "+95.765", "unresolved"):
            self.assertIn(figure, stocks)

    def test_product_sequence_barriers_and_conflict(self):
        terms = transcription("appendix-14-")
        self.assertEqual(re.findall(r"(?m)^\| (\d+) · ", terms), list(map(str, range(1, 11))))
        for phrase in ("ten business days", "at or below 70%", "at or below 80%",
                       "at or below 85%", "1.15 + r = 85%", "1 + r = 70%", "show both"):
            self.assertIn(phrase, terms)
        manual = transcription("course-manual-module-08-")
        for number, sheet in ((2, 3), (6, 8), (7, 9)):
            self.assertRegex(manual, rf"(?m)^\| 8\.{number} · .* \| {sheet} \|$")

    def test_notices_and_form_order(self):
        memorandum = transcription("appendix-12-")
        self.assertIn("90 days' notice", memorandum)
        self.assertIn("30 days", memorandum)
        transfer = transcription("appendix-21-")
        headings = ("1. BILL OF SALE", "2. DATE", "3. PARTIES", "4. RECITALS",
                    "5. THIS BILL OF SALE WITNESSES", "6. “IN WITNESS, etc.”")
        positions = [transfer.index(s) for s in headings]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("actual allocation at the end of each quarter", transcription("appendix-22-"))

    def test_floating_rate_printed_and_recomputed_coupons(self):
        prefix = "course-manual-module-04-"
        page = source_page(prefix, 96)
        note = transcription(prefix)
        for name, base, spread in re.findall(
            r"(SONIA|SOFR) at ([\d.]+)% gives ([\d.]+)%", note
        ):
            self.assertIn(base + "%", page)
            self.assertEqual(Decimal(base) + Decimal("0.45"), Decimal(spread), name)
        self.assertIn("SONIA + 45 basis points", page)
        self.assertIn("SOFR plus 45 b.p.", page)
        self.assertIn("would again be 3.7%", page)
        self.assertIn("SONIA at 3.25% gives 3.70%", note)
        self.assertIn("SOFR at 3.35% gives 3.80%", note)
        self.assertIn("prints 3.7%", note)

    def test_reverse_convertible_deducts_the_fall_despite_symbolic_sign(self):
        prefix = "appendix-14-"
        terms, exercise = (source_page(prefix, p) for p in (99, 100))
        self.assertIn("Coupon minus (EF80i minus EF80f", terms)
        self.assertIn("Coupon minus (EF80f - EF80i", exercise)
        self.assertIn("3520 - 2816", exercise)
        # Independent check by valuing the impaired capital plus the coupon.
        redemption = Decimal(2816) / 3520 + Decimal("0.12")
        self.assertIn(f"1.12 − (3520 − 2816) ÷ 3520 = {redemption}", transcription(prefix))

    def test_fund_issue_prices_and_first_quarter_fee(self):
        prefix = "appendix-12-"
        note = " ".join(transcription(prefix).split())
        self.assertIn("qualified by reference to the detailed information", source_page(prefix, 51))
        self.assertIn("$[100,000] per share", source_page(prefix, 52))
        self.assertIn("[US $1,000] per share", source_page(prefix, 66))
        self.assertIn("[US$1,000] per share", source_page(prefix, 82))
        self.assertIn("management fee will be pro-rated", source_page(prefix, 71))
        for term in ("$[100,000] per share", "[US $1,000]", "$500,000 initial minimum",
                     "pro-rated for the first partial quarter"):
            self.assertIn(term, note)

    def test_fund_redemption_for_an_additional_purchase(self):
        prefix = "appendix-12-"
        note = " ".join(transcription(prefix).split())
        self.assertIn("when the amount redeemed was invested", source_page(prefix, 67))
        self.assertIn("from the initial investment", source_page(prefix, 85))
        self.assertIn("signed by all registered shareholders", source_page(prefix, 68))
        self.assertIn("true, lawful and beneficial owner", source_page(prefix, 85))
        self.assertIn("not less than [30] days", source_page(prefix, 82))
        for term in ("investment being redeemed", "initial investment", "2% before",
                     "first anniversary itself unspecified", "second anniversary the fee is nil",
                     "all registered shareholders' signatures", "beneficial ownership"):
            self.assertIn(term, note)

    def test_partnership_drawdown_authority_and_fee_deadline(self):
        prefix = "appendix-16-"
        note = " ".join(transcription(prefix).split())
        self.assertIn("11. Authority and Powers of the Manager", source_page(prefix, 113))
        self.assertIn("11. POWERS OF THE GENERAL PARTNER", source_page(prefix, 119))
        self.assertIn("to issue Drawdown Notices", source_page(prefix, 119))
        self.assertNotIn("Drawdown Notices", source_page(prefix, 118))
        self.assertIn("13.3 Within 14 days of the disposal", source_page(prefix, 121))
        self.assertIn("prior to any Distributions", source_page(prefix, 121))
        self.assertIn("clause 9 p. 118 with clause 11.4 p. 119", ROUTES.read_text(encoding="utf-8"))
        self.assertIn("Clause 11.4 empowers the GP to issue Drawdown Notices", note)
        self.assertIn("within 14 days of disposal and before any distribution", note)

    def test_partnership_written_consent_differs_from_meeting_at_exactly_half(self):
        prefix = "appendix-16-"
        definitions = source_page(prefix, 115)
        self.assertEqual(definitions.count("means the written consent"), 2)
        self.assertIn("exceed 50 per cent", definitions)
        self.assertIn("equal or exceed 75%", definitions)
        self.assertIn("at least 50% of Total Participations", source_page(prefix, 124))
        note = " ".join(transcription(prefix).split())
        self.assertIn("Ordinary Consent requires more than 50%", note)
        self.assertIn("Special Consent at least 75%. Both require written consent", note)
        self.assertIn("representing at least 50%, plus any further approval", note)
