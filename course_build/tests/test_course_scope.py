"""Guard the two distribution boundaries without reading any other exam bot."""
import json
import re
import runpy
import unittest

from course_build.catalog import BOTS
from course_build.sources import ROOT

LEGACY_TERMS = (
    "trust_architecture", "power_characteristics", "dispositive discretion",
    "trust_route_validator", "trust_isolation_harness", "conventional trust",
    "action_business", "selected_action_component_ids", "action-precedent",
    "register_of_charges", "upstream_authority_instrument_id", "corporate_upstream",
    "foundation_charter", "foundation_council_resolution", "deed_of_resettlement",
    "complex_transaction", "complex trust/foundation", "company law candidate",
    "trusts: law and practice", "company law and practice", "submit this",
)
FIELDS = {
    "CLI34": {"investment_context","mandate_and_constraints","price_and_period","risk_and_return"},
    "CLI35": {"entity_and_account_status","obligations_and_exceptions","tax_basis_and_period","applicable_regimes"},
}
EXCLUDED = {
    "CLI34": ("CLI35","FATCA","CRS self-certification","compliance_policy","tax_residence",
              "corporate_councillor","foundation_registration","suspicious_activity_report"),
    "CLI35": ("CLI34","bill_of_sale","deed_of_gift","investment_policy_statement","chattel",
              "current ratio","investment management agreement","allocation_schedule"),
}


class CourseScopeTests(unittest.TestCase):
    def test_no_off_subject_rules_or_fixtures_in_either_workflow(self):
        for code, name in BOTS.items():
            folder = ROOT / "KnowledgeBase" / name
            manifest = json.loads((folder/"SOURCE-MANIFEST.json").read_text())
            paths = [*manifest["workflow_files"], "submission-checklist.md"]
            self.assertEqual(len(paths), 15)
            for relative in paths:
                with self.subTest(code=code,file=relative):
                    text = (folder/relative).read_text().casefold()
                    self.assertEqual([term for term in LEGACY_TERMS + EXCLUDED[code]
                                      if term.casefold() in text], [])
                    self.assertNotRegex(text,r"(?:^|[ (\x60])\.\./|(?:trust|company-law)-exam-bot")

    def test_schema_and_instructions_allow_a_plain_calculation(self):
        for code,name in BOTS.items():
            with self.subTest(code=code):
                folder = ROOT / "KnowledgeBase" / name
                schema=json.loads((folder/"routing-v2/schema/route-plan.schema.json").read_text())
                core=(folder/"routing-core.md").read_text()
                validator=runpy.run_path(str(folder/"routing-v2/scripts/validate_route_plan.py"))
                fields=set(validator["CLASSIFICATION_FIELDS"])
                self.assertEqual(fields, FIELDS[code] | {
                    "jurisdiction_factors","actor_capacities","relationships","lifecycle_stages"})
                self.assertTrue(fields.isdisjoint(schema["required"]))
                self.assertNotIn("requested_document_chain",schema["required"])
                for field in fields:
                    self.assertIn(field, schema["properties"])
                    self.assertIn(f"`{field}`",core)
                self.assertEqual(schema["properties"]["exam_code"]["const"],code)
                self.assertIn(schema["properties"]["schema_version"]["const"],core)
                self.assertIn("calculation_required",schema["properties"]["answer_unit"]["required"])

    def test_external_cross_references_remain_distinct_from_local_sources(self):
        for code,name in BOTS.items():
            folder=ROOT/"KnowledgeBase"/name
            content=(folder/"Content.md").read_text()
            # These references belong to the publisher's original text.
            modules=set()
            for path in folder.glob("Course-Manual-Module-*.md"):
                main,_,notes=path.read_text().partition("\n## Footnotes\n")
                clean=main.partition("## Verified layout transcription")[0]+"\n"+notes
                clean=re.sub(r"(?m)^> \*\*Editorial check .*","",clean)
                if re.search(r"Trusts?: Law and Practice"," ".join(clean.split()),re.I):
                    modules.add(int(path.name.split("-")[3]))
            self.assertEqual(modules,{1,10,12} if code=="CLI34" else {10})
            self.assertIn("external",content.split("## Known source and index warnings")[1])
            self.assertIn("different", (folder/"CLAUDE.md").read_text())
            if code=="CLI35":
                self.assertRegex(content,r"(?m)^\| 10 · [^\n]+\| 4, 5 \|$")
                self.assertRegex(content,r"(?m)^\| 6 · [^\n]+\| 1 \|$")
            else:
                self.assertIn("specimen instrument in Task 1A is not supplied",content)

    def test_investment_and_reporting_activities_remain_available(self):
        for code,name in BOTS.items():
            schema=json.loads((ROOT/"KnowledgeBase"/name/"routing-v2/schema/route-plan.schema.json").read_text())
            defs=schema["$defs"]
            documents=set(defs["instrument"]["properties"]["kind"]["enum"])
            roles=set(defs["entity"]["properties"]["capacities"]["items"]["enum"])
            self.assertTrue({"trustee","company","director","beneficiary"} <= roles)
            if code=="CLI34":
                self.assertTrue({"bill_of_sale","investment_policy_statement","agreement","deed_of_release"} <= documents)
                self.assertTrue({"holder","limited_partner","investment_manager","custodian"} <= roles)
            else:
                self.assertTrue({"risk_register","risk_plan","self_certification","tax_report","checklist"} <= documents)
                self.assertTrue({"non_reporting_financial_institution","foundation","nominee","reportable_person"} <= roles)
