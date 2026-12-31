"""Check CLI35 routes and annotations against the retained course text."""
from collections import Counter
import re
import unittest

from course_build.catalog import BOTS
from course_build.sources import ROOT
from course_build.tax_layout import enhance, _APPENDIX_CHECKS, _MANUAL_CHECKS


def without_reading_aids(text):
    body, divider, notes = text.partition("\n## Footnotes\n")
    body = body.split("## Verified layout transcription")[0]
    body = re.sub(r"(?m)^> \*\*Editorial check · PDF p\. .*\n", "", body)
    return body.rstrip() + "\n" + divider + notes


class TaxAccuracyTests(unittest.TestCase):
    folder = ROOT / "KnowledgeBase" / BOTS["CLI35"]
    routes = (ROOT / "course_build" / "routes" / "CLI35.md").read_text()

    def assert_passage(self, volume, page, *terms):
        pattern = f"Course-Manual-Module-{volume:02}-*.md" if isinstance(volume, int) else f"{volume}-*.md"
        path, = self.folder.glob(pattern)
        source = without_reading_aids(path.read_text()).split("## Footnotes")[0]
        passage = source.split(f"### PDF page {page}\n")[1].split("### PDF page ")[0]
        original = " ".join(passage.split("**Column view of the same page**")[0].split())
        for term in terms:
            self.assertIn(term, original, f"{path.name}, PDF p. {page}: {term!r}")

    def assert_route(self, number, *terms):
        route = self.routes.split(f"### {number}. ")[1].split("\n### ")[0]
        for term in terms:
            self.assertIn(term, route)

    def test_individual_residence_can_skip_vital_interests(self):
        self.assert_passage(4, 113, "in both states one moves on to the second tie-breaker",
                            "in either state one moves straight to the third tie-breaker, habitual abode")
        self.assert_passage(4, 114, "7.3.3 Dual residence and third countries")
        self.assert_route(5, "With homes in both, check centre of vital interests",
                          "With neither, go straight to habitual abode", "third-country treaties separately")
        self.assertIn("With neither, go straight to habitual abode", _MANUAL_CHECKS[113])

    def test_partnership_source_character_and_treaty_credits(self):
        self.assert_passage(5, 139, "2.1.10 Foreign-source income", "partners might lose any relief")
        self.assert_passage(5, 140, "what tax credit is available to the partnership or its partners")
        self.assert_route(6, "foreign-source income retains its character", "§2.1.10, p. 139",
                          "tax credits", "§2.2 (pp. 140–141)")

    def test_exchange_on_request_standard_and_historical_practice(self):
        self.assert_passage("Appendix-1", 6, "information requested is anticipated to be relevant")
        self.assert_passage(6, 160, "prima facie proof of specific tax evasion")
        self.assert_passage(6, 161, "prima facie evidence of specific tax evasion",
                            "a separate request is necessary for each investigation")
        self.assert_route(7, "Appendix 1** (pp. 5–6)", "Global Forum standard of anticipated relevance",
                          "§§1.1 and 1.3 (pp. 160–161)", "fishing expeditions")

    def test_collective_fund_and_active_entity_take_different_routes(self):
        self.assert_passage(6, 163, "Type C Investment Entity is essentially a collective investment vehicle")
        self.assert_passage(6, 167, "Investment Entities comprise:", "(b) a Type B Investment Entity")
        self.assert_passage(6, 169, "collective investment fund", "are all FFIs and are required to report")
        self.assert_passage(6, 170, "defined as either a Type A or Type B Entity")
        self.assert_passage(6, 177, "An NFE is an Entity that is not a Financial Institution")
        self.assert_passage(6, 179, "Type C Investment Entity, which is a conventional collective investment fund")
        self.assert_passage(6, 183, "3.4.6 Who and what is reported?", "nor do they report Active NFEs")
        self.assert_route(7, "Type C definition (§2.1, p. 163)", "§2.4.2, p. 169", "§3.4.1, p. 179",
                          "Active NFE exclusion (§3.4.6, p. 183)")
        self.assertIn("only Types A and B", _MANUAL_CHECKS[163])

    def test_duty_to_render_accounts_survives_syllabus_exclusion(self):
        self.assert_passage(10, 287, "bookkeeping and the preparation of trust accounts")
        self.assert_passage(10, 289, "periodically, or when required by the beneficiaries")
        self.assert_passage(10, 290, "preparation of trust accounts are beyond the scope",
                            "preparation of financial statements for the underlying company")
        self.assert_route(11, "duty to prepare and render current accounts",
                          "Produce a schedule only if the practice question asks for one")
        self.assertIn("render current accounts", _MANUAL_CHECKS[290])

    def test_6mld_adoption_and_access_dates_are_distinct(self):
        self.assert_passage(1, 15, "Regulation 2024/1624", "6MLD must be adopted by 10 July 2027")
        self.assert_passage(1, 16, "10 July 2025", "10 July 2026", "10 July 2029")
        self.assert_passage(11, 313, "Directive 2024/1640")
        self.assert_passage(11, 315, "6MLD must be adopted by member states by 10 July 2026")
        self.assert_route(12, "Regulation 2024/1624", "Directive 2024/1640", "adoption from register access")
        for date in ("10 July 2026", "10 July 2027"):
            self.assertIn(date, _MANUAL_CHECKS[315])

    def test_annotations_have_a_source_page_and_preserve_its_text(self):
        for pattern, count, checks in (
            ("Course-Manual-Module-*.md", 11, _MANUAL_CHECKS),
            ("Appendix-[1-6]-*.md", 6, _APPENDIX_CHECKS),
        ):
            paths = list(self.folder.glob(pattern))
            self.assertEqual(len(paths), count)
            seen = Counter()
            for path in paths:
                # Exercise the same input whether the package was already rebuilt or not.
                source = without_reading_aids(path.read_text())
                result = enhance(str(path), source)
                self.assertEqual(enhance(path.name, result), result)
                self.assertEqual(source.partition("\n## Footnotes\n")[2],
                                 result.partition("\n## Footnotes\n")[2])
                for page in source.split("### PDF page ")[1:]:
                    number, body = page.split("\n", 1)
                    original = body.split("**Column view of the same page**")[0].split("## Footnotes")[0]
                    self.assertIn(original.strip(), result)
                    if int(number) in checks:
                        seen[int(number)] += 1
                        marker = f"> **Editorial check · PDF p. {number}**"
                        self.assertEqual(result.count(marker), 1)
                        section = result.split(f"### PDF page {number}\n")[1].split("### PDF page ")[0]
                        self.assertIn(f"{marker} {checks[int(number)]}", section.split("## Footnotes")[0])
            self.assertEqual(seen, Counter(checks.keys()))

    def test_fatca_crs_conflicts_do_not_collapse(self):
        for page, terms in (
            (166, ("$50,000", "$1,000,000", "pre-existing")),
            (168, ("31 May", "30 September", "Model 1", "Model 2")),
            (172, ("31 May", "30 September", "more than 25%", "at least 25%")),
            (178, ("Exactly $1 million", "unspecified")),
            (180, ("25% or more", "more than 25%")),
            (184, ("25% or more", "more than 25%")),
        ):
            source = f"### PDF page {page}\n\nPublished text.\n"
            result = enhance("Course-Manual-Module-06-test.md", source)
            for term in terms:
                self.assertIn(term, result)
            self.assertEqual(enhance("Syllabus.md", source), source)
            self.assertEqual(enhance("Appendix-7-test.md", source), source)

    def test_replacement_table_reconciles_assets_and_equity(self):
        source = ("### PDF page 71\n\nPublished text.\n\n"
                  "**Column view of the same page** (machine extracted, check ambiguous cells)\n\n"
                  "| Truncated | View |\n|---|---|\n\n## Footnotes\n\nKeep this note.\n")
        result = enhance("Appendix-4-Preparation-of-corporate-accounts.md", source)
        self.assertNotIn("Truncated", result)
        self.assertIn("Published text.", result)
        self.assertIn("## Footnotes\n\nKeep this note.", result)
        rows = {}
        for row in result.split("### John Doe Investments Ltd")[1].splitlines():
            if row.startswith("| "):
                label, note, detail, total = (cell.strip() for cell in row.strip("|").split("|"))
                if total and total != "Total $":
                    rows[label] = int(total.replace(",", "").replace("(", "-").replace(")", ""))
        self.assertEqual(rows["Fixed assets subtotal"], 9_424_860)
        self.assertEqual(rows["Retained earnings"], 11_486_856)
        self.assertEqual(rows["Net assets"], 11_719_476)
        self.assertEqual(rows["Fixed assets subtotal"] + rows["Net current assets"] +
                         rows["Provision for liabilities"], rows["Net assets"])
        self.assertEqual(sum(rows[k] for k in ("Share capital", "Capital reserve", "Revaluation reserve",
                                               "Retained earnings")), rows["Total shareholders’ equity"])
        self.assertEqual(rows["Total shareholders’ equity"], rows["Net assets"])


if __name__ == "__main__":
    unittest.main()
