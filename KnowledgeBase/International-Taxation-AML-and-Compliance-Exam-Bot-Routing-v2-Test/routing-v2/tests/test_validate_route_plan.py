#!/usr/bin/env python3
"""Focused regression tests for the CLI35 tax, AML and compliance contract."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = PACKAGE_ROOT / "routing-v2/schema/route-plan.schema.json"
VALIDATOR_PATH = PACKAGE_ROOT / "routing-v2/scripts/validate_route_plan.py"

SPEC = importlib.util.spec_from_file_location("cli35_route_validator", VALIDATOR_PATH)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VALIDATOR
SPEC.loader.exec_module(VALIDATOR)


def allowlist_hash(entries: list[dict[str, str]]) -> str:
    encoded = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


class RoutePlanValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.source_root = Path(self.temporary.name)
        self.question_path = self.source_root / "question.md"
        self.question_path.write_text("Advise the customer on the supplied review condition.\n", encoding="utf-8")
        (self.source_root / "SOURCE-MANIFEST.json").write_text(
            json.dumps({"exam_code": VALIDATOR.EXAM_CODE, "files": {}, "bundle_sha256": hashlib.sha256(b"{}").hexdigest()}),
            encoding="utf-8",
        )
        self.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def classification(self, identifier: str, value: str) -> dict[str, object]:
        return {
            "id": identifier,
            "state": "supplied",
            "value": value,
            "deciding_fact_ids": ["fact1"],
            "alternatives": [],
        }

    def base_plan(self) -> dict[str, object]:
        source_hash = hashlib.sha256(self.question_path.read_bytes()).hexdigest()
        allowlist = [{"path": "question.md", "namespace": "exam_question", "role": "incorporated"}]
        zero_counts = {
            "instruments": 0,
            "operative_components": 0,
            "attachments": 0,
            "execution_blocks": 0,
            "records_filings": 0,
        }
        return {
            "schema_version": "route-plan-v2.1",
            "exam_code": "CLI35",
            "plan_id": "plan1",
            "case_refs": [],
            "answer_unit": {
                "id": "unit1",
                "mode": "PROSE",
                "question_ref": "Question 1",
                "subpart_ref": "whole",
                "command_word": "advise",
                "marks": None,
                "calculation_required": False,
                "requested_deliverables": ["advice"],
                "polarity": None,
                "mcq_options": [],
                "selected_option": None,
                "closest_options": [],
            },
            "namespaces": {
                "exam_question": ["question.md"],
                "exam_attachment": [],
                "course_manual": [],
                "course_appendix": [],
            },
            "actor_capacities": [self.classification("actor1", "customer")],
            "facts": [
                {
                    "id": "fact1",
                    "kind": "general",
                    "subject_id": "person1",
                    "value": "customer",
                    "text": "The question asks for advice for a customer.",
                    "material": True,
                    "disposition": "supported",
                }
            ],
            "claims": [
                {
                    "id": "claim1",
                    "kind": "answer_assertion",
                    "option": None,
                    "text": "The requested advice is source-bound.",
                    "disposition": "supported",
                }
            ],
            "entities": [
                {
                    "id": "person1",
                    "entity_type": "human",
                    "capacities": ["customer"],
                    "cardinalities": [],
                }
            ],
            "routes": [
                {
                    "id": "route1",
                    "source": {"namespace": "exam_question", "path": "question.md", "pinpoint": "complete stem"},
                    "requirement": "mandatory",
                    "verdict": "incorporated",
                    "triggering_fact_ids": ["fact1"],
                    "deciding_fact_ids": [],
                    "unique_contribution": "Supplies the facts and requested output.",
                    "deliverable_scope": "requested output",
                    "relationship_set_ids": [],
                    "unresolved": False,
                    "gap_ids": [],
                }
            ],
            "source_access": {
                "allowlist_frozen": True,
                "allowlist_sha256": allowlist_hash(allowlist),
                "allowlist": allowlist,
                "actual_open": [
                    {
                        "path": "question.md",
                        "namespace": "exam_question",
                        "role": "incorporated",
                        "sha256": source_hash,
                    }
                ],
                "forbidden_paths": [],
                "prior_answer_paths": [],
            },
            "route_relationship_sets": [],
            "requested_document_chain": {
                "required": False,
                "instruments": [],
                "expected_counts": copy.deepcopy(zero_counts),
                "actual_counts": copy.deepcopy(zero_counts),
            },
            "materials_gaps": [],
            "final_trace": [
                {
                    "id": "trace1",
                    "route_id": "route1",
                    "contribution": "Supplies the facts and requested output.",
                    "answer_location": "opening analysis",
                }
            ],
            "render_authorization": {
                "decision": "render",
                "input_complete": True,
                "materials_outcome": "answerable",
            },
            "render_gate": {"status": "not_rendered", "validation_report": None},
        }

    def sourced_plan(self) -> dict[str, object]:
        """Add a synthetic passage to the question-only package fixture."""
        plan = self.base_plan()
        file = self.source_root / "Course-Manual-Module-01-Example.md"
        file.write_text("### PDF page 5\n\n## Governing test\n\nApply the stated condition.\n")
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        files = {file.name: digest}
        (self.source_root / "SOURCE-MANIFEST.json").write_text(json.dumps({
            "exam_code": VALIDATOR.EXAM_CODE, "files": files,
            "bundle_sha256": hashlib.sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        }))
        plan["namespaces"]["course_manual"].append(file.name)
        access = plan["source_access"]
        item = dict(path=file.name, namespace="course_manual", role="incorporated")
        access["allowlist"].append(item)
        access["allowlist_sha256"] = allowlist_hash(access["allowlist"])
        access["actual_open"].append(dict(item, sha256=digest))
        route = dict(plan["routes"][0], id="rule", unique_contribution="Supplies the governing test.",
                     source=dict(namespace="course_manual", path=file.name, pinpoint="Governing test", pdf_page=5))
        plan["routes"].append(route)
        plan["final_trace"].append(dict(plan["final_trace"][0], id="ruleTrace", route_id="rule",
                                        contribution=route["unique_contribution"]))
        plan["claims"][0]["route_ids"] = ["rule"]
        return plan

    def validate(self, plan: dict[str, object]) -> tuple[dict[str, object], int]:
        return VALIDATOR.validate(plan, self.schema, self.source_root)

    def as_mcq(self, plan: dict[str, object], selected: str | None, closest: list[str]) -> None:
        plan["answer_unit"].update(
            {
                "mode": "MCQ",
                "command_word": "best",
                "polarity": "best",
                "mcq_options": ["A", "B"],
                "selected_option": selected,
                "closest_options": closest,
            }
        )
        plan["claims"] = [
            {"id": "a1", "kind": "mcq_subclaim", "option": "A", "text": "A proposition", "disposition": "supported"},
            {"id": "ac", "kind": "mcq_option_conclusion", "option": "A", "text": "A conclusion", "disposition": "supported"},
            {"id": "b1", "kind": "mcq_subclaim", "option": "B", "text": "B proposition", "disposition": "refuted"},
            {"id": "bc", "kind": "mcq_option_conclusion", "option": "B", "text": "B conclusion", "disposition": "refuted"},
        ]

        for claim in plan["claims"]:
            claim["route_ids"] = ["rule"]

    def failed_codes(self, report: dict[str, object]) -> set[str]:
        return {
            item["code"]
            for item in report["invariants"]
            if item["status"] == "FAIL"
        }

    def test_clean_source_bound_plan_is_valid(self) -> None:
        report, exit_code = self.validate(self.sourced_plan())
        self.assertEqual(0, exit_code, report["issues"])
        self.assertEqual("VALID", report["status"])

    def test_solution_cannot_be_relabelled_as_question_or_check_only(self):
        for label in ("7", "8"):
            plan=self.sourced_plan()
            name=f"Appendix-{label}-Solutions.md"
            plan["namespaces"]["exam_question"].append(name)
            access=plan["source_access"]
            access["allowlist"].append(dict(path=name,namespace="exam_question",role="check_only"))
            access["allowlist_sha256"]=allowlist_hash(access["allowlist"])
            report,status=self.validate(plan)
            self.assertEqual(status,1)
            self.assertIn("FORBIDDEN_SOURCE_ACCESS",self.failed_codes(report))

    def test_wrong_exam_code_is_rejected(self) -> None:
        plan = self.sourced_plan()
        plan["exam_code"] = "WRONG_COURSE"
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("SCHEMA", {issue["code"] for issue in report["issues"]})

    def test_tax_compliance_entity_type_is_schema_supported(self) -> None:
        plan = self.sourced_plan()
        plan["entities"][0] = {
            "id": "rfi1",
            "entity_type": "financial_institution",
            "capacities": ["reporting_financial_institution"],
            "cardinalities": [],
        }
        plan["facts"][0]["subject_id"] = plan["entities"][0]["id"]
        report, exit_code = self.validate(plan)
        self.assertEqual(0, exit_code, report["issues"])

    def test_empty_plan_is_rejected(self) -> None:
        plan = self.sourced_plan()
        for key in ("facts", "claims", "entities", "routes"):
            plan[key] = []
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("SCHEMA", {issue["code"] for issue in report["issues"]})

    def test_nonexistent_or_fake_actual_open_is_rejected(self) -> None:
        plan = self.sourced_plan()
        plan["namespaces"]["exam_question"] = ["ghost.md"]
        plan["routes"][0]["source"]["path"] = "ghost.md"
        plan["source_access"]["allowlist"] = [
            {"path": "ghost.md", "namespace": "exam_question", "role": "incorporated"}
        ]
        plan["source_access"]["allowlist_sha256"] = allowlist_hash(plan["source_access"]["allowlist"])
        plan["source_access"]["actual_open"] = [
            {"path": "ghost.md", "namespace": "exam_question", "role": "incorporated", "sha256": "0" * 64}
        ]
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("SOURCE_FILE_INTEGRITY", self.failed_codes(report))

    def test_compound_mcq_requires_one_conclusion_per_option(self) -> None:
        plan = self.sourced_plan()
        plan["answer_unit"].update(
            {
                "mode": "MCQ",
                "command_word": "best",
                "polarity": "best",
                "mcq_options": ["A", "B"],
                "selected_option": "A",
                "closest_options": ["A", "B"],
            }
        )
        plan["claims"] = [
            {"id": "a1", "kind": "mcq_subclaim", "option": "A", "text": "A first proposition", "disposition": "supported"},
            {"id": "ac", "kind": "mcq_option_conclusion", "option": "A", "text": "A conclusion", "disposition": "supported"},
            {"id": "b1", "kind": "mcq_subclaim", "option": "B", "text": "B first proposition", "disposition": "refuted"},
        ]
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("FACT_CLAIM_DISPOSITIONS", self.failed_codes(report))

    def test_relationship_set_selection_is_enforced(self) -> None:
        plan = self.sourced_plan()
        plan["routes"][0]["relationship_set_ids"] = ["set1"]
        plan["route_relationship_sets"] = [
            {
                "id": "set1",
                "kind": "AND prerequisite",
                "route_ids": ["route1"],
                "selection_state": "selected",
                "selected_route_ids": [],
                "deciding_fact_ids": ["fact1"],
            }
        ]
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("RELATIONSHIP_SELECTION", self.failed_codes(report))

    def test_route_can_participate_in_selected_xor_and_sequence_sets(self) -> None:
        plan = self.sourced_plan()
        route2 = copy.deepcopy(plan["routes"][0])
        route2.update(
            {
                "id": "route2",
                "requirement": "optional",
                "verdict": "checked_not_relevant",
                "unique_contribution": "Preserves the rejected alternative.",
                "relationship_set_ids": ["choice1"],
            }
        )
        plan["routes"][0]["relationship_set_ids"] = ["choice1", "sequence1"]
        plan["routes"].append(route2)
        plan["route_relationship_sets"] = [
            {
                "id": "choice1",
                "kind": "XOR",
                "route_ids": ["route1", "route2"],
                "selection_state": "selected",
                "selected_route_ids": ["route1"],
                "deciding_fact_ids": ["fact1"],
            },
            {
                "id": "sequence1",
                "kind": "SEQUENCE",
                "route_ids": ["route1"],
                "selection_state": "selected",
                "selected_route_ids": ["route1"],
                "deciding_fact_ids": ["fact1"],
            },
        ]
        plan["final_trace"].append(
            {
                "id": "trace2",
                "route_id": "route2",
                "contribution": "Preserves the rejected alternative.",
                "answer_location": "rejected alternative",
            }
        )
        report, exit_code = self.validate(plan)
        self.assertEqual(0, exit_code, report["issues"])

    def test_and_is_unordered_but_sequence_is_ordered(self) -> None:
        plan = self.sourced_plan()
        route2 = copy.deepcopy(plan["routes"][0])
        route2.update(
            {
                "id": "route2",
                "unique_contribution": "Supplies the prerequisite authority.",
                "relationship_set_ids": ["set1"],
            }
        )
        plan["routes"][0]["relationship_set_ids"] = ["set1"]
        plan["routes"].append(route2)
        plan["final_trace"].append(
            {
                "id": "trace2",
                "route_id": "route2",
                "contribution": "Supplies the prerequisite authority.",
                "answer_location": "authority analysis",
            }
        )
        relationship_set = {
            "id": "set1",
            "kind": "AND prerequisite",
            "route_ids": ["route1", "route2"],
            "selection_state": "selected",
            "selected_route_ids": ["route2", "route1"],
            "deciding_fact_ids": ["fact1"],
        }
        plan["route_relationship_sets"] = [relationship_set]

        report, exit_code = self.validate(plan)
        self.assertEqual(0, exit_code, report["issues"])

        relationship_set["kind"] = "SEQUENCE"
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("RELATIONSHIP_SELECTION", self.failed_codes(report))

    def test_unresolved_mcq_may_omit_selection_and_closest_options(self) -> None:
        plan = self.sourced_plan()
        self.as_mcq(plan, None, [])
        # A genuine tie rather than an unexplained refusal to select a unique winner.
        for item in plan["claims"]:
            item["disposition"] = "supported"
        plan["render_authorization"] = {
            "decision": "do_not_render",
            "input_complete": True,
            "materials_outcome": "materials do not resolve",
        }
        report, exit_code = self.validate(plan)
        self.assertEqual(0, exit_code, report["issues"])

    def test_null_mcq_selection_is_invalid_when_rendering_is_authorized(self) -> None:
        plan = self.sourced_plan()
        self.as_mcq(plan, None, [])
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("FACT_CLAIM_DISPOSITIONS", self.failed_codes(report))

    def test_impossible_entity_capacity_is_rejected(self) -> None:
        plan = self.sourced_plan()
        plan["entities"][0]["capacities"] = ["corporate_trustee"]
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("ENTITY_CAPACITY", self.failed_codes(report))

    def test_foundation_allows_additional_valid_capacity(self) -> None:
        plan = self.sourced_plan()
        plan["entities"][0]["entity_type"] = "foundation"
        plan["entities"][0]["capacities"] = ["foundation", "beneficiary"]
        report, exit_code = self.validate(plan)
        self.assertEqual(0, exit_code, report["issues"])

    def test_checked_route_requires_real_check_only_open(self) -> None:
        plan = self.sourced_plan()
        plan["routes"][0]["requirement"] = "optional"
        plan["routes"][0]["verdict"] = "checked_not_relevant"
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("SOURCE_ALLOWLIST", self.failed_codes(report))

    def example_document(self):
        plan = self.sourced_plan()
        plan["answer_unit"].update(mode="DRAFTING", command_word="prepare")
        plan["claims"][0].update(kind="document_assertion", text="The requested review covers this period.")
        document = dict(
            id="deliverable", sequence=1, kind="report", actor_id="person1",
            target_instrument="Review report", route_ids=["rule"], scope="working",
            operative_components=[dict(id="findings", source_component_id="claim1",
                                       status="produced", unresolved=False, gap_ids=[])],
            execution_required=False, execution_blocks=[], attachments=[], records_filings=[],
        )
        chain = plan["requested_document_chain"]
        chain.update(required=True, instruments=[document])
        for key in ("expected_counts", "actual_counts"):
            chain[key].update(instruments=1, operative_components=1)
        return plan, document

    def add_signature(self, plan, document, actor="person1"):
        chain = plan["requested_document_chain"]
        document["execution_required"] = True
        block = dict(id="sign"+str(len(document["execution_blocks"])+1), actor_id=actor, status="produced",
                     signatories=[dict(human=True, name_or_placeholder="Officer A", is_placeholder=False)],
                     unresolved=False, gap_ids=[])
        document["execution_blocks"].append(block)
        for key in ("expected_counts","actual_counts"):
            chain[key]["execution_blocks"] += 1
        return block

    def test_requested_instrument_needs_substantive_content(self):
        plan, doc = self.example_document()
        doc["operative_components"][0]["status"] = "omitted"
        doc["records_filings"].append(dict(id="record",kind="other",status="produced",unresolved=False,gap_ids=[]))
        for key in ("expected_counts","actual_counts"):
            plan["requested_document_chain"][key].update(operative_components=0,records_filings=1)
        self.assert_invalid(plan,"DOCUMENT_COUNT_RECONCILIATION")

    def test_drafting_and_an_unsigned_extract(self):
        plan, doc = self.example_document()
        doc.update(kind="clause", actor_id=None, scope="extract")
        self.assert_valid(plan)
        doc["execution_required"] = True
        self.assert_invalid(plan,"DOCUMENT_COUNT_RECONCILIATION")
        self.add_signature(plan,doc)
        self.assert_invalid(plan,"DOCUMENT_COUNT_RECONCILIATION")
        plan,doc = self.example_document()
        doc["operative_components"][0]["status"]="placeholder"
        self.assert_invalid(plan,"MATERIALS_GAP_PRESERVATION")
        plan["answer_unit"]["mode"]="PROSE"
        self.assert_invalid(plan,"DOCUMENT_COUNT_RECONCILIATION")
        plan,doc = self.example_document()
        del plan["requested_document_chain"]
        self.assert_invalid(plan,"DOCUMENT_COUNT_RECONCILIATION")

    def test_per_party_execution_and_declared_authority(self):
        plan, doc = self.example_document()
        self.add_signature(plan,doc)
        plan["entities"].append(dict(id="person2",entity_type="human",capacities=["other"],cardinalities=[]))
        second = self.add_signature(plan,doc,"person2")
        second["signatories"][0].update(name_or_placeholder="Officer B",authority_route_ids=["route1"])
        self.assert_valid(plan)
        second["signatories"][0]["authority_route_ids"]=["missing"]
        self.assert_invalid(plan,"DOCUMENT_AUTHORITY")
        second["signatories"][0]["authority_route_ids"]=["route1"]
        plan["requested_document_chain"]["actual_counts"]["execution_blocks"]=1
        self.assert_invalid(plan,"DOCUMENT_COUNT_RECONCILIATION")

    def test_missing_signer_is_a_visible_execution_gap(self):
        plan, doc = self.example_document()
        block=self.add_signature(plan,doc)
        block["signatories"][0]["name_or_placeholder"]="[name]"
        self.assert_invalid(plan,"DOCUMENT_AUTHORITY")
        block["signatories"][0]["is_placeholder"]=True
        self.assert_invalid(plan,"MATERIALS_GAP_PRESERVATION")
        block.update(status="placeholder",unresolved=True,gap_ids=["signer"])
        plan["materials_gaps"]=[dict(id="signer",description="Missing name",resolution="placeholder",
                                     affected_ids=[block["id"]])]
        self.assert_invalid(plan,"RENDER_GATE")
        plan["render_authorization"].update(decision="render_with_placeholders",materials_outcome="answerable with placeholders")
        self.assert_valid(plan)
        block.update(status="produced",unresolved=False,gap_ids=[])
        block["signatories"][0].update(is_placeholder=False,name_or_placeholder="Officer A")
        self.assert_invalid(plan,"MATERIALS_GAP_PRESERVATION")

    def test_an_actor_needs_consistent_signer_count_and_capacity(self):
        plan,doc=self.example_document()
        self.add_signature(plan,doc)
        plan["facts"].append(dict(plan["facts"][0],id="count",kind="cardinality",value=0))
        actor=plan["entities"][0]
        actor.update(entity_type="company",capacities=["company"],
                     cardinalities=[dict(kind="signatories",count=0,fact_ids=["count"])])
        self.assert_invalid(plan,"DOCUMENT_AUTHORITY")
        actor["cardinalities"][0]["count"]=1
        plan["facts"][-1]["value"]=1
        self.assert_valid(plan)
        actor.update(entity_type="account",capacities=["account"])
        self.assert_invalid(plan,"ENTITY_CAPACITY")

    def test_omit_irrelevant_classifications_and_document_chain(self):
        plan=self.sourced_plan()
        for name in VALIDATOR.CLASSIFICATION_FIELDS:
            plan.pop(name,None)
        del plan["requested_document_chain"]
        plan["entities"]=[]
        plan["facts"][0]["subject_id"]=None
        self.assert_valid(plan)
        plan["actor_capacities"]=[self.classification("role","participant")]
        plan["actor_capacities"][0]["deciding_fact_ids"]=[]
        self.assert_invalid(plan,"CLASSIFICATION_SUPPORT")

    def test_ambiguous_ids_and_unsupported_sole_claim(self):
        plan=self.sourced_plan()
        plan["claims"][0]["id"]="fact1"
        self.assert_invalid(plan,"MATERIALS_GAP_PRESERVATION")
        plan=self.sourced_plan()
        plan["claims"][0]["disposition"]="not outcome-changing"
        self.assert_invalid(plan,"CLAIM_EVIDENCE")

    def test_compound_commands_and_unfilled_workings(self):
        for text in ("Calculate and explain", "Explain, then compute the effect", "Show your workings"):
            plan=self.sourced_plan()
            plan["answer_unit"]["command_word"]=text
            self.assert_invalid(plan,"CALCULATION_EVIDENCE")
        plan=self.sourced_plan()
        plan["answer_unit"]["requested_deliverables"]=["Calculate the change","Interpret the result"]
        self.assert_invalid(plan,"CALCULATION_EVIDENCE")
        plan["answer_unit"]["requested_deliverables"]=["Explain how to calculate the change"]
        self.assert_valid(plan)
        plan["answer_unit"].update(calculation_required=True,command_word="calculate")
        row=dict(id="amount",route_ids=["rule"],inputs="1 and 2",formula="a / b",
                 substitution="1 / 2",units="fraction",rounding="exact",result="TBC",independent_check="TBC")
        plan["calculations"]=[row]
        self.assert_invalid(plan,"CALCULATION_EVIDENCE")
        row.update(unresolved=True,gap_ids=["data"])
        self.assert_invalid(plan,"MATERIALS_GAP_PRESERVATION")
        plan["materials_gaps"]=[dict(id="data",description="Conflicting conventions",
                                     resolution="conditional",affected_ids=["amount"])]
        plan["render_authorization"].update(decision="render_with_placeholders",materials_outcome="conditional answer")
        self.assert_valid(plan)
        del plan["answer_unit"]["calculation_required"]
        self.assert_invalid(plan,"SCHEMA")

    def test_disjunction_and_neither_are_not_conjunctions(self):
        for logic,left,right,truth in (
            ("any",True,False,True),("all",True,False,False),("neither",False,False,True),
            ("neither",False,True,False),("exactly_one",True,True,False),("exactly_one",False,True,True)
        ):
            with self.subTest(logic=logic,left=left,right=right):
                plan=self.sourced_plan()
                self.as_mcq(plan,"A",["A","B"])
                plan["answer_unit"].update(polarity="correct" if truth else "incorrect")
                a,ac,b,bc=plan["claims"]
                a["disposition"]="supported" if left else "refuted"
                plan["claims"].append(dict(a,id="a2",disposition="supported" if right else "refuted"))
                ac.update(logic=logic,disposition="supported" if truth else "refuted")
                b["disposition"]=bc["disposition"]="refuted" if truth else "supported"
                self.assert_valid(plan)
                del ac["logic"]
                self.assert_invalid(plan,"FACT_CLAIM_DISPOSITIONS")
                ac.update(logic=logic,disposition=b["disposition"])
                self.assert_invalid(plan,"FACT_CLAIM_DISPOSITIONS")

    def test_best_answer_ranking_cannot_manufacture_a_winner(self):
        plan=self.sourced_plan()
        self.as_mcq(plan,"A",["A","B"])
        plan["claims"][2]["disposition"]="supported"
        plan["claims"][3]["disposition"]="partly true but not best"
        self.assert_invalid(plan,"FACT_CLAIM_DISPOSITIONS")
        plan["claims"][3]["ranking_reason"]="B covers the initial step only. A also addresses review."
        self.assert_valid(plan)
        plan["answer_unit"]["polarity"]="correct"
        self.assert_invalid(plan,"FACT_CLAIM_DISPOSITIONS")
        plan["answer_unit"]["polarity"]="best"
        plan["claims"][2]["disposition"]="materials do not resolve"
        self.assert_invalid(plan,"FACT_CLAIM_DISPOSITIONS")

    def test_abstention_needs_a_blocker_if_one_option_wins(self):
        plan=self.sourced_plan()
        self.as_mcq(plan,None,[])
        plan["render_authorization"].update(decision="do_not_render",materials_outcome="materials do not resolve")
        self.assert_invalid(plan,"FACT_CLAIM_DISPOSITIONS")

    def test_pinpoint_requires_whole_terms_and_number_boundaries(self):
        text="### PDF page 9\n## 12.1 Review\nA limit of 125% and reference 3.2.1 apply."
        for term in ("##",".","2.1 Review","2.1","25%","12.1 Rev"):
            self.assertFalse(VALIDATOR.course_pinpoint_matches(text,dict(pinpoint=term,pdf_page=9)),term)
        for term in ("12.1 Review","125%","3.2.1","Review"):
            self.assertTrue(VALIDATOR.course_pinpoint_matches(text,dict(pinpoint=term,pdf_page=9)),term)

    def test_conditional_route_needs_a_linked_gap(self):
        plan=self.sourced_plan()
        route=dict(plan["routes"][-1],id="maybe",requirement="optional",verdict="conditional")
        plan["routes"].append(route)
        plan["final_trace"].append(dict(plan["final_trace"][-1],id="maybeTrace",route_id="maybe"))
        self.assert_invalid(plan,"MATERIALS_GAP_PRESERVATION")
        route.update(unresolved=True,gap_ids=["miss"])
        plan["materials_gaps"]=[dict(id="miss",description="Incomplete exception",resolution="conditional",affected_ids=["maybe"])]
        plan["render_authorization"].update(decision="render_with_placeholders",materials_outcome="conditional answer")
        self.assert_valid(plan)

    def test_xor_choices_cannot_both_be_selected_elsewhere(self):
        plan=self.sourced_plan()
        other=dict(plan["routes"][-1],id="other",relationship_set_ids=["either","both"])
        plan["routes"][-1]["relationship_set_ids"]=["either","both"]
        plan["routes"].append(other)
        plan["final_trace"].append(dict(plan["final_trace"][-1],id="otherTrace",route_id="other"))
        choice=dict(id="either",kind="XOR",route_ids=["rule","other"],selection_state="selected",
                    selected_route_ids=["rule"],deciding_fact_ids=["fact1"])
        plan["route_relationship_sets"]=[choice,dict(choice,id="both",kind="AND prerequisite",
                                                     selected_route_ids=["rule","other"])]
        self.assert_invalid(plan,"RELATIONSHIP_SELECTION")
        choice.update(selection_state="unresolved",selected_route_ids=[],deciding_fact_ids=[])
        plan["materials_gaps"]=[dict(id="miss",description="Unrelated missing date",resolution="conditional",affected_ids=["fact1"])]
        plan["render_authorization"].update(decision="render_with_placeholders",materials_outcome="conditional answer")
        self.assert_invalid(plan,"MATERIALS_GAP_PRESERVATION")

    def assert_invalid(self, plan, code):
        report, status = self.validate(plan)
        self.assertEqual(status, 1, report)
        self.assertIn(code, {item["code"] for item in report["issues"]}, report)

    def assert_valid(self, plan):
        report, status = self.validate(plan)
        self.assertEqual(status, 0, report["issues"])

    def test_question_only_or_orphaned_assertion_cannot_render(self):
        self.assert_invalid(self.base_plan(), "CLAIM_EVIDENCE")
        for ids in ([], ["route1"], ["unknown"], ["rule", "unknown"]):
            with self.subTest(ids=ids):
                plan = self.sourced_plan()
                plan["claims"][0]["route_ids"] = ids
                self.assert_invalid(plan, "CLAIM_EVIDENCE")
        plan = self.sourced_plan()
        plan["claims"] = []
        self.assert_invalid(plan, "CLAIM_EVIDENCE")

    def test_check_only_source_does_not_support_claim(self):
        plan = self.sourced_plan()
        plan["routes"][-1].update(verdict="checked_not_relevant", requirement="optional")
        access = plan["source_access"]
        for field in ("allowlist", "actual_open"):
            access[field][-1]["role"] = "check_only"
        access["allowlist_sha256"] = allowlist_hash(access["allowlist"])
        self.assert_invalid(plan, "CLAIM_EVIDENCE")

    def test_allowlist_must_equal_actual_and_hash_must_be_boolean_locked(self):
        plan = self.sourced_plan()
        access = plan["source_access"]
        access["allowlist"].append(dict(path="unused.md", namespace="exam_attachment", role="check_only"))
        plan["namespaces"]["exam_attachment"] = ["unused.md"]
        access["allowlist_sha256"] = allowlist_hash(access["allowlist"])
        self.assert_invalid(plan, "SOURCE_ALLOWLIST")
        plan = self.sourced_plan()
        plan["source_access"]["allowlist_frozen"] = 1
        self.assert_invalid(plan, "SCHEMA")

    def test_verified_course_pinpoint_and_pdf_page(self):
        plan = self.sourced_plan()
        source = plan["routes"][-1]["source"]
        source["pinpoint"] = "apply the   stated CONDITION."
        self.assert_valid(plan)
        source["pdf_page"] = 6
        self.assert_invalid(plan, "SOURCE_PINPOINT")
        del source["pdf_page"]
        source["pinpoint"] = "a non-existent exception"
        self.assert_invalid(plan, "SOURCE_PINPOINT")
        source["pinpoint"] = "    "
        self.assert_invalid(plan, "SCHEMA")

    def test_syllabus_layout_and_footnotes_retain_their_own_pages(self):
        text = """## Module 1 — Learning outcomes

### Syllabus PDF page 7

Objective text

### Syllabus PDF page 8

Last page

## Verified layout transcriptions

### Corrected table (Course Manual PDF pp. 3–4, 6)

Restored denominator

## Footnotes

1. Note text.  *(PDF p. 9)*
"""
        for term, good, bad in (
            ("Module 1", 7, 8), ("Objective", 7, 8), ("Note text", 9, 8),
            ("Corrected table", 4, 8), ("Restored denominator", 6, 5),
        ):
            with self.subTest(term=term):
                self.assertTrue(VALIDATOR.course_pinpoint_matches(text, dict(pinpoint=term, pdf_page=good)))
                self.assertFalse(VALIDATOR.course_pinpoint_matches(text, dict(pinpoint=term, pdf_page=bad)))

    def test_shared_file_supports_multiple_pinpoints_but_not_an_editorial_note(self):
        text = ("### PDF page 5\nOriginal heading\n"
                "> **Editorial check · PDF p. 5** Editorial recommendation\n"
                "### PDF page 6\nSecond heading\n")
        for item in (dict(pinpoint="Editorial recommendation", pdf_page=5), dict(pinpoint="Editorial recommendation")):
            self.assertFalse(VALIDATOR.course_pinpoint_matches(text, item))
        self.assertTrue(VALIDATOR.course_pinpoint_matches(text, dict(pinpoint="Second heading", pdf_page=6)))
        self.assertTrue(VALIDATOR.course_pinpoint_matches(text, dict(pinpoint="Original heading", pdf_page=5)))
        plan = self.sourced_plan()
        second = copy.deepcopy(plan["routes"][-1])
        second.update(id="check", verdict="checked_not_relevant", requirement="optional",
                      unique_contribution="Condition not engaged.")
        second["source"]["pinpoint"] = "Apply the stated condition."
        plan["routes"].append(second)
        plan["final_trace"].append(dict(plan["final_trace"][-1], id="checkTrace", route_id="check",
                                        contribution=second["unique_contribution"]))
        self.assert_valid(plan)

    def test_symlinked_directory_is_rejected_before_reading(self):
        plan = self.sourced_plan()
        actual = self.source_root / "actual"
        actual.mkdir()
        self.question_path.rename(actual / "question.md")
        (self.source_root / "alias").symlink_to(actual, target_is_directory=True)
        name = "alias/question.md"
        plan["namespaces"]["exam_question"] = [name]
        plan["routes"][0]["source"]["path"] = name
        access = plan["source_access"]
        access["allowlist"][0]["path"] = name
        access["actual_open"][0]["path"] = name
        access["allowlist_sha256"] = allowlist_hash(access["allowlist"])
        self.assert_invalid(plan, "SOURCE_FILE_INTEGRITY")

    def test_material_facts_marked_used_must_be_linked(self):
        plan = self.sourced_plan()
        plan["answer_unit"]["marks"] = 2.5
        plan["facts"].append(dict(plan["facts"][0], id="amount", value=0.55))
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan["routes"][0]["triggering_fact_ids"].append("amount")
        self.assert_valid(plan)

    def test_boolean_is_not_an_exact_count(self):
        plan = self.sourced_plan()
        plan["facts"].append(dict(plan["facts"][0], id="count", kind="cardinality", value=True))
        plan["entities"][0]["cardinalities"] = [dict(kind="signatories", count=1, fact_ids=["count"])]
        self.assert_invalid(plan, "ENTITY_CARDINALITY_SUPPORT")
        plan["facts"][-1]["value"] = 1
        self.assert_valid(plan)

    def test_trust_can_be_an_rfi_without_being_an_executing_actor(self):
        plan = self.sourced_plan()
        entity = plan["entities"][0]
        entity.update(entity_type="trust", capacities=["trust", "reporting_financial_institution"])
        self.assert_valid(plan)
        entity["capacities"].append("corporate_trustee")
        self.assert_invalid(plan, "ENTITY_CAPACITY")

    def test_actor_free_question_and_unknown_actor_are_distinct(self):
        plan = self.sourced_plan()
        plan["entities"] = []
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan["facts"][0]["subject_id"] = None
        self.assert_valid(plan)

    def test_calculation_needs_complete_source_bound_workings(self):
        plan = self.sourced_plan()
        plan["answer_unit"]["command_word"] = " Calculate "
        plan["facts"][0]["value"] = 0.25
        plan["answer_unit"]["calculation_required"] = False
        self.assert_invalid(plan, "CALCULATION_EVIDENCE")
        plan["calculations"] = [dict(id="rate", route_ids=["rule"], inputs="1 and 4",
                                     formula="part / whole", substitution="1 / 4",
                                     units="fraction", rounding="exact", result="0.25",
                                     independent_check="4 × 0.25 = 1")]
        self.assert_invalid(plan, "CALCULATION_EVIDENCE")
        plan["answer_unit"]["calculation_required"] = True
        self.assert_valid(plan)
        plan["calculations"][0]["route_ids"] = ["route1"]
        self.assert_invalid(plan, "CALCULATION_EVIDENCE")
        plan["calculations"][0]["units"] = " "
        self.assert_invalid(plan, "SCHEMA")
        plan = self.sourced_plan()
        plan["answer_unit"]["calculation_required"] = True
        self.assert_invalid(plan, "CALCULATION_EVIDENCE")

    def test_mcq_polarity_and_unique_winner(self):
        plan = self.sourced_plan()
        self.as_mcq(plan, "A", ["A", "B"])
        self.assert_valid(plan)
        for polarity in ("incorrect", "except", "not"):
            with self.subTest(polarity=polarity):
                plan["answer_unit"].update(polarity=polarity, selected_option="A")
                self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
                plan["answer_unit"]["selected_option"] = "B"
                self.assert_valid(plan)
        plan["answer_unit"].update(polarity="other", selected_option="A")
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan["answer_unit"]["target_verdict"] = "supported"
        self.assert_valid(plan)
        plan["claims"][-1]["disposition"] = "supported"
        plan["claims"][-2]["disposition"] = "supported"
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")

    def test_mcq_propositions_and_conclusions_need_concordant_evidence(self):
        plan = self.sourced_plan()
        self.as_mcq(plan, "A", ["A", "B"])
        for disposition in ("used - outcome", "refuted", "materials do not resolve"):
            with self.subTest(disposition=disposition):
                plan["claims"][0]["disposition"] = disposition
                self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan["claims"][0].update(disposition="supported", route_ids=[])
        self.assert_invalid(plan, "CLAIM_EVIDENCE")

    def test_incomplete_question_can_stop_without_inventing_sources_or_claims(self):
        plan = self.base_plan()
        plan["facts"][0].update(disposition="input gap", subject_id=None, text="Options missing")
        for field in VALIDATOR.CLASSIFICATION_FIELDS:
            plan.pop(field, None)
        plan["answer_unit"].update(mode="MCQ", command_word="calculate")
        plan["entities"] = []
        plan["claims"] = []
        plan["render_authorization"].update(decision="do_not_render", input_complete=False,
                                             materials_outcome="materials do not resolve")
        self.assert_valid(plan)
        plan["render_authorization"]["decision"] = "render"
        self.assert_invalid(plan, "RENDER_GATE")

    def test_materials_gap_must_be_visible_and_identify_the_affected_row(self):
        plan = self.sourced_plan()
        plan["claims"].append(dict(plan["claims"][0], id="gapClaim", disposition="materials gap", route_ids=[]))
        self.assert_invalid(plan, "MATERIALS_GAP_PRESERVATION")
        plan["render_authorization"].update(decision="render_with_placeholders", materials_outcome="conditional answer")
        plan["materials_gaps"] = [dict(id="gap1", description="No form supplied",
                                       resolution="conditional", affected_ids=["route1"])]
        self.assert_invalid(plan, "MATERIALS_GAP_PRESERVATION")
        plan["materials_gaps"][0]["affected_ids"] = ["gapClaim"]
        self.assert_valid(plan)
        plan["claims"][1]["disposition"] = "input gap"
        self.assert_invalid(plan, "RENDER_GATE")

    def test_a_real_page_is_required_for_a_paginated_course_passage(self):
        plan = self.sourced_plan()
        del plan["routes"][1]["source"]["pdf_page"]
        self.assert_invalid(plan, "SOURCE_PINPOINT")

    def qualified_mcq(self, uncertain="A"):
        rule = "Standard requests normally receive an initial review before a decision."
        question = ("What typically happens to a standard request? "
                    "A. An initial check. B. A decision without the usual review.")
        self.question_path.write_text(question)
        plan = self.sourced_plan()
        self.as_mcq(plan, "A", ["A", "B"])
        plan["facts"][0].update(text="A standard request.", value="standard")
        plan["entities"] = []
        plan["facts"][0]["subject_id"] = None
        plan.pop("actor_capacities", None)
        plan["answer_unit"].update(command_word="typically", practice_choice=dict(
            basis="minor_wording" if uncertain == "A" else "ordinary_assumption",
            qualification="Read check as the initial review in the ordinary process.",
            literal_rule=rule, limitation="The passage allows exceptional handling.",
            why_selected="The stated normal step is a review.",
            why_rival_weaker="Bypassing review needs an exception absent from the facts.",
            rule_route_id="rule", uniquely_defensible=True, general_qualitative=True))
        source = plan["routes"][1]["source"]
        passage = self.source_root / source["path"]
        passage.write_text("### PDF page 5\n\n## Governing test\n\n" + rule)
        digest = hashlib.sha256(passage.read_bytes()).hexdigest()
        files = {passage.name: digest}
        (self.source_root / "SOURCE-MANIFEST.json").write_text(json.dumps(dict(
            exam_code=VALIDATOR.EXAM_CODE, files=files, bundle_sha256=allowlist_hash(files))))
        plan["source_access"]["actual_open"][1]["sha256"] = digest
        ids = []
        for row in plan["claims"]:
            row["text"] = "Initial check" if row["option"] == "A" else "Bypass review"
            if row["option"] == uncertain:
                row["disposition"] = "materials do not resolve"
                ids.append(row["id"])
        plan["materials_gaps"] = [dict(id="scope", resolution="conditional",
            description="The ordinary process is stated, not every exception.", affected_ids=ids)]
        plan["render_authorization"].update(decision="render_with_placeholders",
                                            materials_outcome="conditional answer")
        return plan

    def test_practice_choice_can_qualify_the_winner_or_an_uncertain_rival(self):
        for disputed in ("A", "B"):
            plan = self.qualified_mcq(disputed)
            report, status = self.validate(plan)
            self.assertEqual(status, 0, report)
            self.assertEqual(report["mcq_selection"], "best_available_practice")
            del plan["answer_unit"]["practice_choice"]
            self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan = self.sourced_plan()
        self.as_mcq(plan, "A", ["A", "B"])
        self.assertEqual(self.validate(plan)[0]["mcq_selection"], "strict")

    def test_practice_choice_needs_disclosure_and_verified_evidence(self):
        for field in ("literal_rule", "qualification", "limitation", "why_selected", "why_rival_weaker"):
            plan = self.qualified_mcq()
            del plan["answer_unit"]["practice_choice"][field]
            self.assert_invalid(plan, "SCHEMA")
        for field in ("general_qualitative", "uniquely_defensible"):
            plan = self.qualified_mcq()
            plan["answer_unit"]["practice_choice"][field] = False
            self.assert_invalid(plan, "SCHEMA")
        plan = self.qualified_mcq()
        plan["render_authorization"]["decision"] = "render"
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan = self.qualified_mcq()
        plan["answer_unit"]["practice_choice"]["rule_route_id"] = "route1"
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan = self.qualified_mcq()
        plan["claims"][0]["route_ids"] = []
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan = self.qualified_mcq()
        plan["routes"][1]["source"]["pdf_page"] = 9
        self.assert_invalid(plan, "SOURCE_PINPOINT")

    def test_practice_rule_must_be_on_the_cited_page(self):
        plan = self.qualified_mcq()
        plan["answer_unit"]["practice_choice"]["literal_rule"] = "All requests are approved automatically."
        self.assert_invalid(plan, "SOURCE_PINPOINT")

    def test_practice_choice_never_overrides_ties_or_refutations(self):
        for verdict in ("supported", "refuted", "materials do not resolve"):
            plan = self.qualified_mcq()
            for row in plan["claims"]:
                row["disposition"] = verdict
            self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan = self.qualified_mcq("B")
        plan["answer_unit"]["selected_option"] = "B"
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")

    def test_practice_choice_preserves_strict_boundaries(self):
        for polarity in ("not", "except", "incorrect"):
            plan = self.qualified_mcq()
            plan["answer_unit"]["polarity"] = polarity
            self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan = self.qualified_mcq()
        plan["answer_unit"]["calculation_required"] = True
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan = self.qualified_mcq()
        plan["jurisdiction_factors"] = [dict(self.classification("j","State X"),kind="governing_law")]
        self.assert_invalid(plan, "FACT_CLAIM_DISPOSITIONS")
        plan = self.qualified_mcq()
        plan["render_authorization"]["input_complete"] = False
        self.assert_invalid(plan, "RENDER_GATE")
        plan = self.qualified_mcq()
        plan["facts"][0]["disposition"] = "input gap"
        self.assert_invalid(plan, "RENDER_GATE")

    def test_mcq_blocker_distinguishes_a_tie_no_match_and_missing_evidence(self):
        for verdict, reason in (("supported", "multiple matching options"),
                                ("refuted", "no matching option"),
                                ("materials do not resolve", "unresolved evidence")):
            plan = self.sourced_plan()
            self.as_mcq(plan, None, [])
            plan["answer_unit"]["polarity"] = "correct"
            for row in plan["claims"]:
                row["disposition"] = verdict
            plan["render_authorization"].update(decision="do_not_render",
                                                 materials_outcome="materials do not resolve")
            report, status = self.validate(plan)
            self.assertEqual(status, 0, report)
            self.assertEqual(report["mcq_blocker"], reason)

    def test_reviewed_numbered_exhibit_and_renamed_excluded_material(self):
        plan = self.sourced_plan()
        path = "exhibits/exam-7.md"
        exhibit = self.source_root / path
        exhibit.parent.mkdir()
        exhibit.write_text("Exam appendix 7. Synthetic account balance.", encoding="utf-8")
        digest = hashlib.sha256(exhibit.read_bytes()).hexdigest()
        plan["namespaces"]["exam_attachment"].append(path)
        item = dict(path=path, namespace="exam_attachment", role="incorporated")
        access = plan["source_access"]
        access["allowlist"].append(item)
        access["allowlist_sha256"] = allowlist_hash(access["allowlist"])
        access["actual_open"].append(dict(item, sha256=digest))
        route = dict(plan["routes"][0], id="ledger", unique_contribution="Supplied account balance.",
                     source=dict(path=path, namespace="exam_attachment", pinpoint="Exam appendix 7"))
        plan["routes"].append(route)
        plan["final_trace"].append(dict(plan["final_trace"][0], id="ledgerTrace",
                                       route_id="ledger", contribution=route["unique_contribution"]))
        self.assert_valid(plan)
        from unittest.mock import patch
        with patch.object(VALIDATOR,"FORBIDDEN_SOURCE_HASHES",{digest}):
            self.assert_invalid(plan,"FORBIDDEN_SOURCE_ACCESS")

    def test_render_authorization_must_match_gaps(self) -> None:
        plan = self.sourced_plan()
        plan["render_authorization"]["decision"] = "do_not_render"
        report, exit_code = self.validate(plan)
        self.assertEqual(1, exit_code)
        self.assertIn("RENDER_GATE", self.failed_codes(report))


if __name__ == "__main__":
    unittest.main()
