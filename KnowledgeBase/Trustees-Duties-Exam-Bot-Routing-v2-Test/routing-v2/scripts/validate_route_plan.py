#!/usr/bin/env python3
"""Validate a source-bound structured pre-answer RoutePlan for CLI34.

The validator intentionally reads no free-form answer prose.  It first enforces the
checked-in JSON Schema with a small dependency-free schema walker, then applies the
cross-field routing invariants that JSON Schema cannot express conveniently.

Exit codes are stable: 0 valid, 1 invalid RoutePlan, 2 input/schema/tool error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SCHEMA = ROOT / "routing-v2/schema/route-plan.schema.json"
EXAM_CODE = "CLI34"
SUBJECT = "Trustees' Duties — Investment and Management of the Trust Fund"
REPORT_VERSION = "route-plan-validation-report-v1"
SUCCESS_DISPOSITIONS = {"used - outcome", "used - content", "supported"}
GAP_DISPOSITIONS = {"input gap", "materials gap", "materials do not resolve"}
OPTION_VERDICTS = {"supported", "refuted", "partly true but not best", "materials do not resolve"}
NON_ACTORS = {"trust", "purpose_trust", "security", "property", "chattel"}
INCLUDED_STATUSES = {"produced", "placeholder"}
INVARIANT_CODES = (
    "NONEMPTY_PLAN",
    "FACT_CLAIM_DISPOSITIONS",
    "CLAIM_EVIDENCE",
    "CALCULATION_EVIDENCE",
    "SOURCE_PINPOINT",
    "CLASSIFICATION_SUPPORT",
    "ENTITY_CARDINALITY_SUPPORT",
    "ENTITY_CAPACITY",
    "SOURCE_NAMESPACE",
    "SOURCE_ALLOWLIST",
    "SOURCE_FILE_INTEGRITY",
    "FORBIDDEN_SOURCE_ACCESS",
    "RELATIONSHIP_SELECTION",
    "BRANCH_DECIDING_FACT",
    "DOCUMENT_AUTHORITY",
    "DOCUMENT_COUNT_RECONCILIATION",
    "MATERIALS_GAP_PRESERVATION",
    "FINAL_ROUTE_TRACE",
    "RENDER_GATE",
)

CLASSIFICATION_FIELDS = (
    "jurisdiction_factors",
    "investment_context",
    "actor_capacities",
    "mandate_and_constraints",
    "relationships",
    "lifecycle_stages",
    "price_and_period",
    "risk_and_return",
)
COURSE_NAMESPACES = {"course_manual", "course_appendix"}


@dataclass(frozen=True, order=True)
class Issue:
    code: str
    path: str
    message: str
    severity: str = "critical"

    def as_dict(self) -> dict[str, str]:
        return {
            "severity": self.severity,
            "code": self.code,
            "path": self.path,
            "message": self.message,
        }


class Collector:
    def __init__(self) -> None:
        self.issues: list[Issue] = []
        self.failed_invariants: set[str] = set()
        self.mcq_blocker: str | None = None

    def add(self, invariant: str, path: str, message: str) -> None:
        self.failed_invariants.add(invariant)
        self.issues.append(Issue(invariant, path, message))

    def schema(self, path: str, message: str) -> None:
        self.failed_invariants.add("SCHEMA")
        self.issues.append(Issue("SCHEMA", path, message))


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def canonical_sha256(value: Any) -> str:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return sha256_bytes(encoded)


def json_type_matches(value: Any, expected: str) -> bool:
    if expected == "null":
        return value is None
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "string":
        return isinstance(value, str)
    if expected == "array":
        return isinstance(value, list)
    if expected == "object":
        return isinstance(value, dict)
    return False


def resolve_ref(schema_root: dict[str, Any], ref: str) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"unsupported schema reference: {ref}")
    current: Any = schema_root
    for token in ref[2:].split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        current = current[token]
    if not isinstance(current, dict):
        raise ValueError(f"schema reference does not resolve to an object: {ref}")
    return current


def schema_walk(
    value: Any,
    rule: dict[str, Any],
    schema_root: dict[str, Any],
    path: str,
    collector: Collector,
) -> None:
    """Validate the JSON-Schema subset used by route-plan.schema.json."""

    if "$ref" in rule:
        schema_walk(value, resolve_ref(schema_root, rule["$ref"]), schema_root, path, collector)
        return
    for subrule in rule.get("allOf", []):
        schema_walk(value, subrule, schema_root, path, collector)

    if "const" in rule and (value != rule["const"] or type(value) is not type(rule["const"])):
        collector.schema(path, f"must equal {rule['const']!r}")
    if "enum" in rule and value not in rule["enum"]:
        collector.schema(path, f"must be one of {rule['enum']!r}")

    expected = rule.get("type")
    if expected is not None:
        expected_types = [expected] if isinstance(expected, str) else expected
        if not any(json_type_matches(value, item) for item in expected_types):
            collector.schema(path, f"expected type {expected_types!r}, got {type(value).__name__}")
            return

    if isinstance(value, dict):
        required = rule.get("required", [])
        for key in required:
            if key not in value:
                collector.schema(f"{path}/{key}", "required property is missing")
        properties = rule.get("properties", {})
        if rule.get("additionalProperties") is False:
            for key in sorted(set(value) - set(properties)):
                collector.schema(f"{path}/{key}", "additional property is not permitted")
        for key, subvalue in value.items():
            if key in properties:
                schema_walk(subvalue, properties[key], schema_root, f"{path}/{key}", collector)

    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            collector.schema(path, f"array has fewer than {rule['minItems']} items")
        item_rule = rule.get("items")
        if isinstance(item_rule, dict):
            for index, item in enumerate(value):
                schema_walk(item, item_rule, schema_root, f"{path}/{index}", collector)
        if rule.get("uniqueItems"):
            seen: set[str] = set()
            for index, item in enumerate(value):
                marker = json.dumps(item, sort_keys=True, separators=(",", ":"))
                if marker in seen:
                    collector.schema(f"{path}/{index}", "array item must be unique")
                seen.add(marker)

    if isinstance(value, str):
        if len(value) < rule.get("minLength", 0):
            collector.schema(path, f"string is shorter than {rule['minLength']}")
        if "pattern" in rule and re.search(rule["pattern"], value) is None:
            collector.schema(path, f"string does not match pattern {rule['pattern']!r}")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if isinstance(value, float) and not math.isfinite(value):
            collector.schema(path, "number must be finite")
        if "minimum" in rule and value < rule["minimum"]:
            collector.schema(path, f"value is below minimum {rule['minimum']}")


def index_unique(
    rows: Iterable[dict[str, Any]],
    collection_path: str,
    collector: Collector,
) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(rows):
        row_id = row.get("id")
        if not isinstance(row_id, str):
            continue
        if row_id in indexed:
            collector.add("SCHEMA", f"{collection_path}/{index}/id", f"duplicate id {row_id!r}")
        indexed[row_id] = row
    return indexed


def reference_ids(
    ids: Iterable[str],
    known: dict[str, Any],
    invariant: str,
    path: str,
    collector: Collector,
) -> None:
    for index, item_id in enumerate(ids):
        if item_id not in known:
            collector.add(invariant, f"{path}/{index}", f"unknown reference {item_id!r}")


def is_safe_relative_path(value: str) -> bool:
    path = PurePosixPath(value)
    return (
        bool(path.parts) and not path.is_absolute() and ".." not in path.parts
        and path.as_posix() == value and "\\" not in value and "\x00" not in value
    )


def load_source_manifest(source_root: Path, collector: Collector) -> dict[str, str]:
    manifest_path = source_root / "SOURCE-MANIFEST.json"
    try:
        if manifest_path.is_symlink():
            raise ValueError("source manifest cannot be a symlink")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(manifest, dict):
            raise ValueError("source manifest must be an object")
        if manifest.get("exam_code") != EXAM_CODE:
            raise ValueError(f"expected source manifest for {EXAM_CODE}")
        files = manifest["files"]
        if not isinstance(files, dict) or not all(isinstance(key, str) and isinstance(value, str) for key, value in files.items()):
            raise ValueError("files must map paths to SHA-256 strings")
        bundle = sha256_bytes(json.dumps(files, sort_keys=True, separators=(",", ":")).encode())
        if bundle != manifest.get("bundle_sha256"):
            raise ValueError("source manifest bundle hash mismatch")
        return files
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, ValueError) as error:
        collector.add("SOURCE_FILE_INTEGRITY", "/source_access", f"cannot load SOURCE-MANIFEST.json: {error}")
        return {}


def course_pinpoint_matches(text: str, source: dict[str, Any]) -> bool:
    """Match a literal heading or excerpt, including separately collected footnotes."""
    def normal(value: str) -> str:
        return " ".join(value.casefold().split())

    # An editorial warning can direct a check but is not the source passage.
    text = re.sub(r"(?m)^> \*\*Editorial check · PDF p\. .*$", "", text)
    wanted = normal(source["pinpoint"])
    if not any(ch.isalnum() for ch in wanted):
        return False
    # A short quote is valid, but 2.1 must not match 12.1 or 3.2.1,
    # and 25% must not match 125%. Preserve punctuation in quoted passages.
    left = r"(?<!\w)" if wanted[0].isalnum() else ""
    right = r"(?!\w)" if wanted[-1].isalnum() else ""
    if wanted[0].isdigit():
        left += r"(?<!\d[.,])"
    if wanted[-1].isdigit():
        right += r"(?![.,]\d)"
    needle = re.compile(left + re.escape(wanted) + right)

    def contains(passage: str) -> bool:
        return needle.search(normal(passage)) is not None

    page = source.get("pdf_page")
    if page is None:
        return contains(text)

    body, _, notes = text.partition("\n## Footnotes\n")
    # The syllabus puts module titles immediately before the first page marker.
    body = re.sub(r"(?m)^(## Module [^\n]+)\n+(### Syllabus PDF page \d+)$", r"\2\n\1", body)
    parts = re.split(r"(?m)^## (?:Verified layout transcription[s]?|Ratio formulae with the fraction bars restored)[ \t]*$", body)
    sections = re.split(r"(?m)^### (?:Syllabus )?PDF page (\d+)[ \t]*$", parts[0])
    for number, passage in zip(sections[1::2], sections[2::2]):
        if int(number) == page and contains(passage):
            return True
    # Appended layouts belong to the pages in their own headings, never by
    # default to the last page of the body. A range asserts block membership.
    for layout in parts[1:]:
        for block in re.split(r"(?m)(?=^### )", layout):
            heading = block.strip().partition("\n")[0]
            pages = re.search(r"\bPDF pp?\. ([\d, –-]+)\)", heading)
            if pages and contains(block):
                for start, end in re.findall(r"(\d+)(?:\s*[–-]\s*(\d+))?", pages[1]):
                    if int(start) <= page <= int(end or start):
                        return True
            if not pages and any(
                re.match(rf"^\|\s*{page}\s*\|", row) and contains(row)
                for row in block.splitlines()
            ):
                return True
    return any(
        f"*(PDF p. {page})*" in note and contains(note)
        for note in notes.splitlines()
    )


def is_placeholder(text: str) -> bool:
    """Recognise explicit blanks without mistaking bracketed arithmetic for missing data."""
    return bool(re.fullmatch(
        r"(?:\[[^\d\]]*\]|<[^>]*>|_+|[-–—.]+|\?+|TBC|TBD|TODO|unknown|missing|placeholder|to be (?:confirmed|supplied|determined))",
        text.strip(), re.IGNORECASE,
    ))


def is_substantive(route: dict[str, Any]) -> bool:
    source = route["source"]
    return (route["verdict"] == "incorporated" and source["namespace"] in COURSE_NAMESPACES
            and source["path"] != "Syllabus.md" and route["deliverable_scope"] != "background/check only")


def validate_evidence(
    plan: dict[str, Any],
    claims: dict[str, dict[str, Any]],
    routes: dict[str, dict[str, Any]],
    collector: Collector,
) -> None:
    """Check source links and declared workings, not the substance or arithmetic."""
    unit = plan["answer_unit"]
    rendering = plan["render_authorization"]["decision"] != "do_not_render"
    incorporated = {key for key, row in routes.items() if row["verdict"] == "incorporated"}
    substantive = {key for key, row in routes.items() if is_substantive(row)}
    if rendering:
        if not any(routes[key]["source"]["namespace"] == "exam_question" for key in incorporated):
            collector.add("CLAIM_EVIDENCE", "/routes", "a rendered unit needs its incorporated exam question")
        if not any(row["disposition"] in SUCCESS_DISPOSITIONS | {"refuted"} for row in claims.values()):
            collector.add("CLAIM_EVIDENCE", "/claims", "no substantive claim to render")

    for claim_id, claim in claims.items():
        ids = claim.get("route_ids", [])
        path = f"/claims/{claim_id}/route_ids"
        reference_ids(ids, routes, "CLAIM_EVIDENCE", path, collector)
        if claim["disposition"] in GAP_DISPOSITIONS:
            continue
        if set(ids) - incorporated:
            collector.add("CLAIM_EVIDENCE", path, "a resolved claim cannot rely on discarded or conditional routes")
        if rendering and not substantive.intersection(ids):
            collector.add("CLAIM_EVIDENCE", path, "a resolved claim needs an incorporated manual or appendix passage")

    calculations = index_unique(plan.get("calculations", []), "/calculations", collector)
    # Match instructions, not a passing mention such as "explain how to calculate".
    command = re.compile(
        r"(?:^|[,;:.]\s*|\b(?:and|then)\s+)(?:please\s+)?"
        r"(?:calculate|compute|show\s+(?:your\s+|the\s+)?(?:workings?|calculations?))\b",
        re.IGNORECASE,
    )
    needs_calculation = unit.get("calculation_required") or any(
        command.search(text.strip()) for text in [unit["command_word"], *unit["requested_deliverables"]]
    )
    if rendering and not unit["calculation_required"] and (needs_calculation or calculations):
        collector.add("CALCULATION_EVIDENCE", "/answer_unit/calculation_required",
                      "a calculation instruction or declared workings require the calculation flag")
    if rendering and needs_calculation and not calculations:
        collector.add("CALCULATION_EVIDENCE", "/calculations", "requested calculation is missing its workings")
    for calculation_id, row in calculations.items():
        ids = set(row["route_ids"])
        unfinished = any(is_placeholder(row[field]) for field in
                         ("inputs", "formula", "substitution", "units", "rounding", "result", "independent_check"))
        if unfinished and not row.get("unresolved"):
            collector.add("CALCULATION_EVIDENCE", f"/calculations/{calculation_id}",
                          "an unfilled calculation must be marked unresolved and linked to a gap")
        if ids - incorporated or not ids.intersection(substantive):
            collector.add("CALCULATION_EVIDENCE", f"/calculations/{calculation_id}/route_ids",
                          "workings need an incorporated manual or appendix and only incorporated routes")


def option_truth(parts: list[str], logic: str) -> str:
    """Evaluate the declared connective, without treating missing evidence as falsity."""
    true = parts.count("supported")
    false = parts.count("refuted")
    unknown = len(parts) - true - false
    if logic == "all":
        if false:
            return "refuted"
        result = True
    elif logic in {"any", "neither"}:
        if true:
            return "supported" if logic == "any" else "refuted"
        result = logic == "neither"
    else:  # exactly_one
        if true > 1:
            return "refuted"
        result = true == 1
    if unknown:
        return "materials do not resolve"
    return "supported" if result else "refuted"


def validate_practice_choice(plan, claims, routes, gaps, collector):
    """Keep the literal evidence record separate from an explicitly qualified choice."""
    unit = plan["answer_unit"]
    choice = unit["practice_choice"]
    auth = plan["render_authorization"]
    path = "/answer_unit/practice_choice"

    def reject(reason):
        collector.add("FACT_CLAIM_DISPOSITIONS", path, reason)

    if (unit["mode"] != "MCQ" or not unit["selected_option"] or not auth["input_complete"]
            or auth["decision"] != "render_with_placeholders" or auth["materials_outcome"] != "conditional answer"):
        reject("a practice choice requires a complete MCQ and conditional rendering")
    if unit["polarity"] not in {"correct", "best", "other"} or unit.get("target_verdict", "supported") != "supported":
        reject("only a positive selection may use a practice qualification")
    if (unit["calculation_required"] or plan.get("calculations") or plan.get("jurisdiction_factors")
            or any(f["kind"] == "jurisdiction" for f in plan["facts"])):
        reject("calculations and jurisdiction-specific tests require strict support")
    if any(is_placeholder(choice[field]) for field in
           ("qualification", "literal_rule", "limitation", "why_selected", "why_rival_weaker")):
        reject("state the rule, caveat, limitation and comparison without placeholder text")

    # Unknown claims normally have no evidence requirement. This exception requires
    # positive course support for the ordinary reading, including the disputed point.
    rid = choice["rule_route_id"]
    if rid not in routes or not is_substantive(routes[rid]):
        reject("the literal rule needs an incorporated manual or appendix passage")
    disputed = set()
    for key, row in claims.items():
        if row["kind"] == "mcq_option_conclusion" and row["option"] == unit["selected_option"]:
            if rid not in row.get("route_ids", []):
                reject("link the selected conclusion to its governing rule")
        if row["disposition"] in GAP_DISPOSITIONS:
            disputed.add(key)
            ids = row.get("route_ids", [])
            if (row["kind"] not in {"mcq_option_conclusion", "mcq_subclaim"}
                    or row["disposition"] != "materials do not resolve"
                    or not any(i in routes and is_substantive(routes[i]) for i in ids)
                    or any(i not in routes or routes[i]["verdict"] != "incorporated" for i in ids)):
                reject("each uncertain proposition needs incorporated course support for its limited reading")
    if (not disputed or not gaps or any(g["resolution"] != "conditional"
            or not set(g["affected_ids"]) <= disputed for g in gaps.values())
            or any(r["unresolved"] for r in routes.values())
            or any(f["disposition"] in GAP_DISPOSITIONS for f in plan["facts"])
            or any(group["selection_state"] == "unresolved" for group in plan["route_relationship_sets"])):
        reject("only an option-level qualification may remain open")


def validate_option_verdicts(
    unit: dict[str, Any],
    claims: dict[str, dict[str, Any]],
    subclaims: dict[str, list[str]],
    conclusions: dict[str, list[str]],
    collector: Collector,
    *,
    has_blocker: bool,
) -> None:
    """Apply stem polarity only after checking each option on its own terms."""
    verdicts = {}
    polarity = unit["polarity"]
    for option in unit["mcq_options"]:
        if len(conclusions.get(option, [])) != 1 or not subclaims.get(option):
            continue
        row_id = conclusions[option][0]
        row = claims[row_id]
        path = f"/claims/{row_id}"
        verdict = row["disposition"]
        verdicts[option] = verdict
        parts = [claims[key]["disposition"] for key in subclaims[option]]
        if len(parts) > 1 and "logic" not in row:
            collector.add("FACT_CLAIM_DISPOSITIONS", path, "state the logic joining multiple option subclaims")
        if "partly true but not best" in parts:
            collector.add("FACT_CLAIM_DISPOSITIONS", path, "rank whole options, not individual subclaims")
        expected = option_truth(parts, row.get("logic", "all"))
        if verdict == "partly true but not best":
            if polarity != "best" or expected != "supported" or not row.get("ranking_reason"):
                collector.add("FACT_CLAIM_DISPOSITIONS", path,
                              "a lower-ranked true alternative needs a best-answer stem and a specific comparison")
        elif verdict != expected:
            collector.add("FACT_CLAIM_DISPOSITIONS", path,
                          f"option conclusion contradicts the combined subclaims (expected {expected})")
        if "ranking_reason" in row and verdict != "partly true but not best":
            collector.add("FACT_CLAIM_DISPOSITIONS", path, "ranking_reason is only for a lower-ranked true alternative")

    selected = unit["selected_option"]
    target = unit.get("target_verdict")
    if polarity == "other" and target is None:
        collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/target_verdict", "other polarity needs an explicit target verdict")
    elif polarity in {"correct", "best", "incorrect"}:
        expected = "refuted" if polarity == "incorrect" else "supported"
        if target is not None and target != expected:
            collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/target_verdict", "target contradicts the stem polarity")
        target = expected
    else:
        target = target or "refuted"
    winners = {opt for opt, verdict in verdicts.items() if verdict == target}
    unresolved = "materials do not resolve" in verdicts.values()
    if selected is None:
        if unresolved:
            collector.mcq_blocker = "unresolved evidence"
        elif not winners:
            collector.mcq_blocker = "no matching option"
        elif len(winners) > 1:
            collector.mcq_blocker = "multiple matching options"
        else:
            collector.mcq_blocker = "recorded gap"
        if len(winners) == 1 and not unresolved and not has_blocker:
            collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/selected_option",
                          "one option qualifies: identify a genuine blocker or reconcile the verdicts")
    elif "practice_choice" in unit:
        uncertain = {opt for opt, verdict in verdicts.items() if verdict == "materials do not resolve"}
        # A clear literal winner cannot be displaced. Otherwise the one unresolved
        # option must itself be the only candidate left after testing the others.
        if (len(uncertain) != 1 or not uncertain.issubset(unit["closest_options"])
                or (winners and winners != {selected})
                or (not winners and (uncertain != {selected}
                    or any(v != "refuted" for k, v in verdicts.items() if k != selected)))):
            collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/practice_choice",
                          "need one defensible candidate, no tie and one bounded qualification")
    elif winners != {selected} or unresolved:
        collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/selected_option",
                      "the declared verdicts must identify exactly one winner consistent with the stem")


def validate_documents(plan: dict[str, Any], routes: dict[str, dict[str, Any]],
                       entities: dict[str, dict[str, Any]], gaps: dict[str, dict[str, Any]],
                       collector: Collector) -> tuple[set[str], dict[str, dict[str, Any]]]:
    """Check only deliverables requested for this unit and their actual evidence."""
    path = "/requested_document_chain"
    chain = plan.get("requested_document_chain")
    drafting = plan["answer_unit"]["mode"] == "DRAFTING"
    rendering = plan["render_authorization"]["decision"] != "do_not_render"
    if not chain:
        if drafting and rendering:
            collector.add("DOCUMENT_COUNT_RECONCILIATION", path, "a rendered draft needs its recorded deliverables")
        return set(), {}
    instruments = index_unique(chain["instruments"], path + "/instruments", collector)
    if not drafting and (chain["required"] or instruments):
        collector.add("DOCUMENT_COUNT_RECONCILIATION", path, "use a separate drafting unit for operational documents")
    if drafting and rendering and (not chain["required"] or not instruments):
        collector.add("DOCUMENT_COUNT_RECONCILIATION", path, "a rendered draft needs its requested document")
    fields: dict[str, dict[str, Any]] = {}
    counts = dict(instruments=len(instruments), operative_components=0, attachments=0,
                  records_filings=0, execution_blocks=0)
    sequences: set[int] = set()
    for key, doc in instruments.items():
        loc = f"{path}/instruments/{key}"
        if doc["sequence"] in sequences:
            collector.add("DOCUMENT_COUNT_RECONCILIATION", loc, "duplicate document sequence")
        sequences.add(doc["sequence"])
        source_ids = doc["route_ids"]
        reference_ids(source_ids, routes, "CLAIM_EVIDENCE", loc + "/route_ids", collector)
        sources = [routes[s] for s in source_ids if s in routes]
        if any(row["verdict"] != "incorporated" for row in sources) or (
            rendering and not any(is_substantive(row) for row in sources)
        ):
            collector.add("CLAIM_EVIDENCE", loc, "cite incorporated drafting guidance or the selected specimen")
        if doc["actor_id"] is not None:
            check_actor(doc["actor_id"], entities, loc, collector)
        for name in ("operative_components", "attachments", "records_filings", "execution_blocks"):
            for item in doc[name]:
                item_loc = f"{loc}/{name}/{item['id']}"
                if item["id"] in fields:
                    collector.add("DOCUMENT_COUNT_RECONCILIATION", item_loc, "duplicate document field id")
                fields[item["id"]] = item
                validate_gap_backing(item, item_loc, gaps, collector)
                if item["status"] in INCLUDED_STATUSES:
                    counts[name] += 1
        if rendering and not any(item["status"] in INCLUDED_STATUSES for item in doc["operative_components"]):
            collector.add("DOCUMENT_COUNT_RECONCILIATION", loc, "a receipt, signature or attachment alone is not substantive content")
        blocks = doc["execution_blocks"]
        if blocks and (not doc["actor_id"] or doc["actor_id"] not in {block["actor_id"] for block in blocks}):
            collector.add("DOCUMENT_AUTHORITY", loc, "identify the primary party among the execution blocks")
        if doc["execution_required"] != bool(blocks) or (doc["kind"] == "clause" and blocks):
            collector.add("DOCUMENT_COUNT_RECONCILIATION", loc, "execution must match the requested scope")
        for block in blocks:
            block_loc = loc + "/execution_blocks/" + block["id"]
            actor = check_actor(block["actor_id"], entities, block_loc, collector)
            signers = block["signatories"]
            for number in actor.get("cardinalities", []):
                if number["kind"] == "signatories" and number["count"] is not None and number["count"] != len(signers):
                    collector.add("DOCUMENT_AUTHORITY", block_loc, "signer count differs from the stated requirement for this party")
            for signer in signers:
                if is_placeholder(signer["name_or_placeholder"]) and not signer["is_placeholder"]:
                    collector.add("DOCUMENT_AUTHORITY", block_loc, "mark the missing signatory explicitly")
                if signer["is_placeholder"] and not block["unresolved"]:
                    collector.add("MATERIALS_GAP_PRESERVATION", block_loc, "a signatory placeholder needs an execution gap")
                for rid in signer.get("authority_route_ids", []):
                    if routes.get(rid, {}).get("verdict") != "incorporated":
                        collector.add("DOCUMENT_AUTHORITY", block_loc, "signing authority must reference an incorporated passage or exhibit")
        if rendering and doc.get("scope", "complete") == "complete":
            # Specimen checks apply only to the requested complete instrument.
            names = {row["source"]["path"].split("-")[1] for row in sources
                     if row["source"]["namespace"] == "course_appendix" and row["source"]["path"].startswith("Appendix-")}
            if doc["kind"] == "investment_policy_statement":
                if not names.intersection({"22", "22A"}) or not blocks:
                    collector.add("DOCUMENT_COUNT_RECONCILIATION", loc, "cite the selected policy and include its execution")
                if "22A" in names:
                    groups = [set(entities.get(b["actor_id"], {}).get("capacities", [])) for b in blocks]
                    if not any(i != j and trustee & {"trustee", "corporate_trustee"} and "investment_manager" in manager
                               for i, trustee in enumerate(groups) for j, manager in enumerate(groups)):
                        collector.add("DOCUMENT_AUTHORITY", loc, "Appendix 22A p. 151 requires separate trustee and manager execution")
            if doc["kind"] == "agreement" and names.intersection({"10", "20"}) and len(blocks) < 2:
                collector.add("DOCUMENT_COUNT_RECONCILIATION", loc, "the selected two-party specimen contains two signature blocks")
            if doc["kind"] in {"bill_of_sale", "deed_of_gift", "deed_of_release"}:
                label = "19" if doc["kind"] == "deed_of_release" else "21"
                if label not in names or not blocks:
                    collector.add("DOCUMENT_COUNT_RECONCILIATION", loc, f"check Appendix {label} and preserve its execution wording")
    if chain["expected_counts"] != chain["actual_counts"] or chain["actual_counts"] != counts:
        collector.add("DOCUMENT_COUNT_RECONCILIATION", path,
                      f"reconcile expected and actual document counts with included content: {counts}")
    return set(instruments), fields


def check_actor(actor_id: str, entities: dict[str, dict[str, Any]], path: str,
                collector: Collector) -> dict[str, Any]:
    actor = entities.get(actor_id, {})
    if not actor:
        collector.add("DOCUMENT_AUTHORITY", path, "document actor must be recorded in this unit")
    elif actor["entity_type"] in NON_ACTORS or set(actor["capacities"]) & NON_ACTORS:
        collector.add("ENTITY_CAPACITY", path, "identify the responsible party, not an asset or arrangement")
    return actor


def validate_invariants(plan: dict[str, Any], collector: Collector, source_root: Path) -> None:
    if plan.get("exam_code") != EXAM_CODE:
        collector.add("SOURCE_NAMESPACE", "/exam_code", f"RoutePlan must target {EXAM_CODE} ({SUBJECT})")
    facts = index_unique(plan.get("facts", []), "/facts", collector)
    claims = index_unique(plan.get("claims", []), "/claims", collector)
    entities = index_unique(plan.get("entities", []), "/entities", collector)
    routes = index_unique(plan.get("routes", []), "/routes", collector)
    gaps = index_unique(plan.get("materials_gaps", []), "/materials_gaps", collector)
    trace = index_unique(plan.get("final_trace", []), "/final_trace", collector)

    authorization = plan["render_authorization"]
    rendering = authorization["decision"] != "do_not_render"
    incomplete = not authorization["input_complete"] and not rendering
    if not facts or not routes:
        collector.add(
            "NONEMPTY_PLAN",
            "",
            "RoutePlan must contain at least one fact and candidate route",
        )

    # A fact marked as used needs a visible effect somewhere in this unit.
    linked_facts = {
        fact_id for field in (*CLASSIFICATION_FIELDS, "route_relationship_sets", "routes")
        for row in plan.get(field, []) for fact_id in row["deciding_fact_ids"]
    }
    linked_facts.update(fact_id for route in routes.values() for fact_id in route["triggering_fact_ids"])
    linked_facts.update(
        fact_id for entity in entities.values() for count in entity["cardinalities"]
        for fact_id in count["fact_ids"]
    )
    for fact_id, fact in facts.items():
        if fact["subject_id"] is not None and fact["subject_id"] not in entities:
            collector.add("FACT_CLAIM_DISPOSITIONS", f"/facts/{fact_id}/subject_id", "subject must be an entity id or null")
        if rendering and fact["material"] and fact["disposition"] in SUCCESS_DISPOSITIONS and fact_id not in linked_facts:
            collector.add("FACT_CLAIM_DISPOSITIONS", f"/facts/{fact_id}", "material fact marked as used has no classification, count or route")
    answer_unit = plan.get("answer_unit", {})
    option_subclaims: dict[str, list[str]] = {}
    option_conclusions: dict[str, list[str]] = {}
    for claim_id, claim in claims.items():
        is_option = claim["kind"] in {"mcq_subclaim", "mcq_option_conclusion"}
        if claim["kind"] != "mcq_option_conclusion" and ("logic" in claim or "ranking_reason" in claim):
            collector.add("FACT_CLAIM_DISPOSITIONS", f"/claims/{claim_id}", "option logic and ranking belong on the conclusion")
        if is_option != (claim["option"] is not None):
            collector.add("FACT_CLAIM_DISPOSITIONS", f"/claims/{claim_id}/option", "only MCQ claims take an option letter")
        if is_option and claim["disposition"] not in OPTION_VERDICTS and not (incomplete and claim["disposition"] == "input gap"):
            collector.add("FACT_CLAIM_DISPOSITIONS", f"/claims/{claim_id}/disposition", "MCQ claims require option verdicts")
        if claim.get("kind") == "mcq_subclaim":
            option_subclaims.setdefault(str(claim.get("option")), []).append(claim_id)
        elif claim.get("kind") == "mcq_option_conclusion":
            option_conclusions.setdefault(str(claim.get("option")), []).append(claim_id)
    if answer_unit.get("mode") == "MCQ":
        options = answer_unit.get("mcq_options", [])
        selected = answer_unit.get("selected_option")
        closest = answer_unit.get("closest_options", [])
        authorization = plan.get("render_authorization", {})
        unresolved_mcq = selected is None
        if len(options) < 2 and not incomplete:
            collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/mcq_options", "a complete MCQ needs at least two options")
        if not rendering and not unresolved_mcq:
            collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/selected_option", "a blocked MCQ must leave its letter null")
        if unresolved_mcq:
            if rendering or (not incomplete and authorization["materials_outcome"] != "materials do not resolve"):
                collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/selected_option", "null selected option is allowed only for a do-not-render, materials-do-not-resolve MCQ")
            if closest and (len(closest) != 2 or any(option not in options for option in closest)):
                collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/closest_options", "unresolved MCQ closest options must be empty or two declared options")
        else:
            if selected not in options:
                collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/selected_option", "selected option must be one declared MCQ option")
            if len(closest) != 2 or any(option not in options for option in closest):
                collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/closest_options", "resolved MCQ must identify two distinct declared closest options")
            elif selected not in closest:
                collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/closest_options", "closest options must include the selected answer")
        if answer_unit.get("polarity") is None and not incomplete:
            collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/polarity", "MCQ must record its exact polarity")
        for option in ([] if incomplete else options):
            subclaims = option_subclaims.get(option, [])
            conclusions = option_conclusions.get(option, [])
            if not subclaims:
                collector.add(
                    "FACT_CLAIM_DISPOSITIONS",
                    "/claims",
                    f"MCQ option {option!r} must have at least one independently disposed subclaim",
                )
            if len(conclusions) != 1:
                collector.add(
                    "FACT_CLAIM_DISPOSITIONS",
                    "/claims",
                    f"MCQ option {option!r} must have exactly one option conclusion; found {len(conclusions)}",
                )
        if incomplete:
            collector.mcq_blocker = "incomplete input"
        else:
            validate_option_verdicts(answer_unit, claims, option_subclaims, option_conclusions,
                                     collector, has_blocker=bool(gaps))
        extras = sorted((set(option_subclaims) | set(option_conclusions)) - set(options))
        if extras:
            collector.add("FACT_CLAIM_DISPOSITIONS", "/claims", f"orphan MCQ option claims: {extras}")
    elif (
        answer_unit.get("mcq_options")
        or answer_unit.get("selected_option") is not None
        or answer_unit.get("closest_options")
        or "target_verdict" in answer_unit
        or option_subclaims
        or option_conclusions
    ):
        collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit", "non-MCQ unit cannot declare MCQ option analysis")
    elif answer_unit.get("polarity") is not None:
        collector.add("FACT_CLAIM_DISPOSITIONS", "/answer_unit/polarity", "non-MCQ unit must leave polarity null")

    validate_evidence(plan, claims, routes, collector)
    if "practice_choice" in answer_unit:
        validate_practice_choice(plan, claims, routes, gaps, collector)

    # Validate only the classifications that affect this unit.
    classification_ids: set[str] = set()
    for name in CLASSIFICATION_FIELDS:
        for index, lock in enumerate(plan.get(name, [])):
            path = f"/{name}/{index}"
            lock_id = lock.get("id")
            if lock_id in classification_ids:
                collector.add("CLASSIFICATION_SUPPORT", f"{path}/id", f"duplicate classification id {lock_id!r}")
            classification_ids.add(lock_id)
            state = lock.get("state")
            value = lock.get("value")
            fact_ids = lock.get("deciding_fact_ids", [])
            reference_ids(fact_ids, facts, "CLASSIFICATION_SUPPORT", f"{path}/deciding_fact_ids", collector)
            if state == "genuinely_unknown":
                if value is not None:
                    collector.add("CLASSIFICATION_SUPPORT", f"{path}/value", "genuinely unknown classification must have null value")
            else:
                if not isinstance(value, str) or not value.strip():
                    collector.add("CLASSIFICATION_SUPPORT", f"{path}/value", f"{state} classification requires a selected value")
                if not fact_ids:
                    collector.add("CLASSIFICATION_SUPPORT", f"{path}/deciding_fact_ids", f"{state} classification requires supporting facts")
                for fact_id in fact_ids:
                    if fact_id in facts and facts[fact_id].get("disposition") not in SUCCESS_DISPOSITIONS:
                        collector.add("CLASSIFICATION_SUPPORT", path, f"classification relies on non-supporting fact {fact_id!r}")

    # Exact role counts are supported only by typed facts for the same entity/value.
    for entity_id, entity in entities.items():
        entity_type = entity.get("entity_type")
        capacities = set(entity["capacities"])
        if entity_type in NON_ACTORS and entity_type not in capacities:
            collector.add("ENTITY_CAPACITY", f"/entities/{entity_id}", "identify the asset or arrangement in its own capacity")
        if entity_type not in NON_ACTORS and capacities & NON_ACTORS:
            collector.add("ENTITY_CAPACITY", f"/entities/{entity_id}", "a person and the asset or arrangement must be separate entities")
        if entity_type == "human" and capacities & {"corporate_trustee", "company", "partnership", "investment_fund"}:
            collector.add("ENTITY_CAPACITY", f"/entities/{entity_id}", "a human cannot hold an organisational capacity")
        if entity_type in NON_ACTORS and capacities != {entity_type}:
            collector.add("ENTITY_CAPACITY", f"/entities/{entity_id}", "do not assign personal roles to assets or arrangements")
        seen_kinds: set[str] = set()
        for index, cardinality in enumerate(entity.get("cardinalities", [])):
            path = f"/entities/{entity_id}/cardinalities/{index}"
            kind = cardinality.get("kind")
            count = cardinality.get("count")
            fact_ids = cardinality.get("fact_ids", [])
            if kind in seen_kinds:
                collector.add("ENTITY_CARDINALITY_SUPPORT", path, f"duplicate cardinality kind {kind!r}")
            seen_kinds.add(kind)
            reference_ids(fact_ids, facts, "ENTITY_CARDINALITY_SUPPORT", f"{path}/fact_ids", collector)
            if count is not None and not fact_ids:
                collector.add("ENTITY_CARDINALITY_SUPPORT", f"{path}/count", "exact cardinality lacks a supplied fact")
            for fact_id in fact_ids:
                fact = facts.get(fact_id, {})
                if fact.get("kind") != "cardinality" or fact.get("subject_id") != entity_id or type(fact.get("value")) is not type(count) or fact.get("value") != count or fact.get("disposition") not in SUCCESS_DISPOSITIONS:
                    collector.add("ENTITY_CARDINALITY_SUPPORT", f"{path}/fact_ids", f"fact {fact_id!r} does not support this entity cardinality")

    # Namespace lists are authoritative, and all route/access paths must be safe and listed.
    namespace_paths = {
        namespace: set(paths)
        for namespace, paths in plan.get("namespaces", {}).items()
    }
    claimed_paths = set()
    for namespace, paths in namespace_paths.items():
        if claimed_paths.intersection(paths):
            collector.add("SOURCE_NAMESPACE", f"/namespaces/{namespace}", "one path cannot occupy multiple namespaces")
        claimed_paths.update(paths)
        for path in paths:
            if not is_safe_relative_path(path):
                collector.add("SOURCE_NAMESPACE", f"/namespaces/{namespace}", f"unsafe path {path!r}")
            if namespace == "course_manual" and not (path.startswith("Course-Manual-Module-") or path=="Syllabus.md"):
                collector.add("SOURCE_NAMESPACE", "/namespaces/course_manual", "expected a manual or syllabus source")
            if namespace == "course_appendix" and not path.startswith("Appendix-"):
                collector.add("SOURCE_NAMESPACE", "/namespaces/course_appendix", "expected an appendix source")
    for route_id, route in routes.items():
        source = route.get("source", {})
        namespace = source.get("namespace")
        path = source.get("path")
        if path not in namespace_paths.get(namespace, set()):
            collector.add("SOURCE_NAMESPACE", f"/routes/{route_id}/source", "route source is absent from its namespace")
        reference_ids(route.get("triggering_fact_ids", []), facts, "SOURCE_NAMESPACE", f"/routes/{route_id}/triggering_fact_ids", collector)
        reference_ids(route.get("deciding_fact_ids", []), facts, "BRANCH_DECIDING_FACT", f"/routes/{route_id}/deciding_fact_ids", collector)
        reference_ids(route.get("gap_ids", []), gaps, "MATERIALS_GAP_PRESERVATION", f"/routes/{route_id}/gap_ids", collector)

    access = plan.get("source_access", {})
    allowlist = access.get("allowlist", [])
    actual_open = access.get("actual_open", [])
    expected_allowlist_hash = hashlib.sha256(
        json.dumps(allowlist, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if access.get("allowlist_sha256") != expected_allowlist_hash:
        collector.add(
            "SOURCE_ALLOWLIST",
            "/source_access/allowlist_sha256",
            "frozen allowlist hash does not match the declared allowlist",
        )
    prohibited = set(access["forbidden_paths"]) | set(access["prior_answer_paths"])
    prohibited.update(route["source"]["path"] for route in routes.values() if route["verdict"] == "forbidden")
    blocked = {item.casefold() for item in prohibited}
    excluded = re.compile(r"Course[- ]Manual[- ]Self[- ]Assessment[- ]Answers|Appendices\.|Course Manual\.", re.IGNORECASE)
    for list_name, entries in (("allowlist", allowlist), ("actual_open", actual_open)):
        for index, entry in enumerate(entries):
            relative = entry["path"]
            if relative.casefold() in blocked or excluded.match(PurePosixPath(relative).name):
                blocked.add(relative.casefold())
                collector.add("FORBIDDEN_SOURCE_ACCESS", f"/source_access/{list_name}/{index}",
                              "forbidden or prior-answer file cannot be opened or converted to check-only access")

    allow_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for index, entry in enumerate(allowlist):
        key = (entry.get("namespace"), entry.get("path"))
        if key in allow_by_key:
            collector.add("SOURCE_ALLOWLIST", f"/source_access/allowlist/{index}", f"duplicate allowlist entry {key!r}")
        allow_by_key[key] = entry
        if entry.get("path") not in namespace_paths.get(entry.get("namespace"), set()):
            collector.add("SOURCE_NAMESPACE", f"/source_access/allowlist/{index}", "allowlist path is absent from its namespace")
    open_keys: set[tuple[str, str]] = set()
    actual_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    course_manifest = load_source_manifest(source_root, collector)
    course_names = {path.casefold() for path in course_manifest}
    course_text: dict[str, str] = {}
    for namespace in ("exam_question", "exam_attachment"):
        for relative in namespace_paths.get(namespace, set()):
            if PurePosixPath(relative).name.casefold() in course_names:
                collector.add("SOURCE_NAMESPACE", f"/namespaces/{namespace}", "course files cannot be relabelled as question files")
                blocked.add(relative.casefold())
    for index, entry in enumerate(actual_open):
        key = (entry.get("namespace"), entry.get("path"))
        if key in open_keys:
            collector.add("SOURCE_ALLOWLIST", f"/source_access/actual_open/{index}", f"duplicate actual-open ledger entry {key!r}")
        open_keys.add(key)
        actual_by_key[key] = entry
        if key not in allow_by_key:
            collector.add("SOURCE_ALLOWLIST", f"/source_access/actual_open/{index}", "actual-open file lies outside frozen allowlist")
        elif allow_by_key[key].get("role") != entry.get("role"):
            collector.add(
                "SOURCE_ALLOWLIST",
                f"/source_access/actual_open/{index}/role",
                "actual-open role does not match the frozen allowlist role",
            )
        relative_path = entry["path"]
        error_path = f"/source_access/actual_open/{index}"
        if not is_safe_relative_path(relative_path):
            collector.add("SOURCE_FILE_INTEGRITY", error_path, "source path is not a canonical relative path")
            continue
        if key not in allow_by_key or relative_path.casefold() in blocked:
            continue
        if relative_path not in namespace_paths[entry["namespace"]]:
            continue
        is_course = entry["namespace"] in COURSE_NAMESPACES
        if is_course and relative_path not in course_manifest:
            collector.add("SOURCE_FILE_INTEGRITY", error_path, "course source is absent from SOURCE-MANIFEST.json")
            continue
        file_path = source_root / relative_path
        try:
            resolved = file_path.resolve(strict=True)
            if resolved != source_root.resolve() / relative_path or not resolved.is_file():
                raise ValueError("source must be a regular file without symlinks under the source root")
            data = resolved.read_bytes()
            actual_hash = sha256_bytes(data)
            if entry["sha256"] != actual_hash:
                collector.add("SOURCE_FILE_INTEGRITY", f"{error_path}/sha256", "declared SHA-256 does not match file bytes")
            if is_course:
                if course_manifest[relative_path] != actual_hash:
                    collector.add("SOURCE_FILE_INTEGRITY", error_path, "course source differs from its manifest hash")
                else:
                    course_text[relative_path] = data.decode("utf-8")
        except (OSError, RuntimeError, ValueError) as error:
            collector.add("SOURCE_FILE_INTEGRITY", error_path, f"cannot verify source: {error}")

    for key in sorted(allow_by_key.keys() - open_keys):
        collector.add("SOURCE_ALLOWLIST", "/source_access/actual_open", f"missing actual-open entry {key!r}")

    # Roles belong to files. A second passage in an incorporated file can be rejected.
    verdicts_by_source: dict[tuple[str, str], set[str]] = {}
    for route in routes.values():
        source = route["source"]
        verdicts_by_source.setdefault((source["namespace"], source["path"]), set()).add(route["verdict"])
    for key, entry in allow_by_key.items():
        verdicts = verdicts_by_source.get(key, set())
        expected_role = ("incorporated" if "incorporated" in verdicts else
                         "conditional" if "conditional" in verdicts else
                         "check_only" if "checked_not_relevant" in verdicts else None)
        if entry["role"] != expected_role:
            collector.add("SOURCE_ALLOWLIST", "/source_access/allowlist", f"file role lacks a matching route for {key!r}")

    for route_id, route_item in routes.items():
        source = route_item.get("source", {})
        key = (source.get("namespace"), source.get("path"))
        text = course_text.get(source["path"])
        choice = answer_unit.get("practice_choice")
        if choice and route_id == choice["rule_route_id"]:
            quote = dict(source, pinpoint=choice["literal_rule"])
            if text is None or not course_pinpoint_matches(text, quote):
                collector.add("SOURCE_PINPOINT", "/answer_unit/practice_choice/literal_rule",
                              "the literal rule must be quoted from the cited course page")
        if (rendering and text is not None and route_item["verdict"] == "incorporated"
                and source.get("pdf_page") is None and re.search(r"(?m)^### (?:Syllabus )?PDF page \d+", text)):
            collector.add("SOURCE_PINPOINT", f"/routes/{route_id}/source/pdf_page",
                          "incorporated course passages with page markers require a PDF position")
        if text is not None and not course_pinpoint_matches(text, source):
            collector.add("SOURCE_PINPOINT", f"/routes/{route_id}/source",
                          "course pinpoint not found in the verified file or specified PDF page")
        requirement = route_item.get("requirement")
        verdict = route_item.get("verdict")
        allowed = allow_by_key.get(key)
        opened = actual_by_key.get(key)
        if requirement == "mandatory" and verdict != "incorporated":
            collector.add(
                "SOURCE_ALLOWLIST",
                f"/routes/{route_id}",
                "mandatory route must be incorporated; conditional, forbidden and check-only candidates are optional until selected",
            )
        if verdict == "incorporated" and requirement != "mandatory":
            collector.add(
                "SOURCE_ALLOWLIST",
                f"/routes/{route_id}/requirement",
                "incorporated route must be marked mandatory after the relevance gate",
            )
        if verdict == "incorporated":
            if allowed is None or allowed.get("role") != "incorporated":
                collector.add(
                    "SOURCE_ALLOWLIST",
                    f"/routes/{route_id}/source",
                    "incorporated route must be frozen in the allowlist with incorporated role",
                )
            if opened is None or opened.get("role") != "incorporated":
                collector.add(
                    "SOURCE_ALLOWLIST",
                    f"/routes/{route_id}/source",
                    "incorporated route source is missing from the actual-open ledger",
                )
            trigger_ids = route_item.get("triggering_fact_ids", [])
            trigger_states = set(SUCCESS_DISPOSITIONS)
            if incomplete and source["namespace"] in {"exam_question", "exam_attachment"}:
                trigger_states.add("input gap")
            if not trigger_ids or not any(facts.get(fact_id, {}).get("disposition") in trigger_states for fact_id in trigger_ids):
                collector.add("SOURCE_ALLOWLIST", f"/routes/{route_id}/triggering_fact_ids", "incorporated route requires a supporting trigger fact")
        elif verdict == "conditional" and allowed is None:
            collector.add(
                "SOURCE_ALLOWLIST",
                f"/routes/{route_id}/source",
                "conditional route must be represented in the frozen allowlist",
            )
        elif verdict == "checked_not_relevant" and (allowed is None or opened is None):
            collector.add("SOURCE_ALLOWLIST", f"/routes/{route_id}/source", "a checked passage requires an actual open")

    # A selected exclusive alternative cannot be reinstated by another group.
    route_memberships: dict[str, set[str]] = {route_id: set() for route_id in routes}
    rejected_alternatives: set[str] = set()
    selected_routes: set[str] = set()
    unresolved_routes: set[str] = set()
    seen_set_ids: set[str] = set()
    for index, relationship_set in enumerate(plan.get("route_relationship_sets", [])):
        set_id = relationship_set.get("id")
        path = f"/route_relationship_sets/{index}"
        kind = relationship_set.get("kind")
        route_ids = relationship_set.get("route_ids", [])
        selected = relationship_set.get("selected_route_ids", [])
        deciding = relationship_set.get("deciding_fact_ids", [])
        if set_id in seen_set_ids:
            collector.add("RELATIONSHIP_SELECTION", f"{path}/id", f"duplicate relationship-set id {set_id!r}")
        seen_set_ids.add(set_id)
        reference_ids(route_ids, routes, "RELATIONSHIP_SELECTION", f"{path}/route_ids", collector)
        reference_ids(selected, routes, "RELATIONSHIP_SELECTION", f"{path}/selected_route_ids", collector)
        reference_ids(deciding, facts, "BRANCH_DECIDING_FACT", f"{path}/deciding_fact_ids", collector)
        if not route_ids:
            collector.add("RELATIONSHIP_SELECTION", f"{path}/route_ids", "relationship set cannot be empty")
        for route_id in route_ids:
            route_memberships.setdefault(route_id, set()).add(set_id)
        if not set(selected).issubset(route_ids):
            collector.add("RELATIONSHIP_SELECTION", f"{path}/selected_route_ids", "selected route is outside relationship set")
        state = relationship_set.get("selection_state")
        if state == "selected":
            valid_shape = (
                (kind == "XOR" and len(selected) == 1)
                or (kind == "AND prerequisite" and set(selected) == set(route_ids))
                or (kind == "SEQUENCE" and selected == route_ids)
                or (kind == "OPTIONAL overlay" and bool(selected) and set(selected).issubset(route_ids))
            )
            if not valid_shape:
                collector.add("RELATIONSHIP_SELECTION", f"{path}/selected_route_ids", f"selected routes do not satisfy {kind} semantics")
            if not deciding:
                collector.add("BRANCH_DECIDING_FACT", f"{path}/deciding_fact_ids", "selected relationship set lacks a deciding fact")
            for fact_id in deciding:
                if fact_id in facts and facts[fact_id].get("disposition") not in SUCCESS_DISPOSITIONS:
                    collector.add("BRANCH_DECIDING_FACT", path, f"relationship set relies on non-deciding fact {fact_id!r}")
            if kind == "XOR":
                rejected_alternatives.update(set(route_ids) - set(selected))
            selected_routes.update(selected)
        elif state == "unresolved":
            if selected:
                collector.add("RELATIONSHIP_SELECTION", f"{path}/selected_route_ids", "unresolved relationship set cannot select routes")
            unresolved_routes.update(route_ids)
        elif state == "not_applicable" and selected:
            collector.add("RELATIONSHIP_SELECTION", f"{path}/selected_route_ids", "not-applicable relationship set cannot select routes")

    for route_id, route in routes.items():
        declared = set(route.get("relationship_set_ids", []))
        actual = route_memberships.get(route_id, set())
        if declared != actual:
            collector.add(
                "RELATIONSHIP_SELECTION",
                f"/routes/{route_id}/relationship_set_ids",
                f"route/set membership mismatch: declared={sorted(declared)}, actual={sorted(actual)}",
            )
        verdict = route.get("verdict")
        if route_id in rejected_alternatives and route_id in selected_routes:
            collector.add("RELATIONSHIP_SELECTION", f"/routes/{route_id}", "a rejected exclusive alternative cannot be selected by another group")
        if route_id in selected_routes and verdict != "incorporated":
            collector.add("RELATIONSHIP_SELECTION", f"/routes/{route_id}/verdict", "route selected by a relationship set must be incorporated")
        if route_id in unresolved_routes and route_id not in selected_routes and verdict != "conditional":
            collector.add("RELATIONSHIP_SELECTION", f"/routes/{route_id}/verdict", "route found only in unresolved sets must remain conditional")
        if declared and verdict == "incorporated" and route_id not in selected_routes:
            collector.add("RELATIONSHIP_SELECTION", f"/routes/{route_id}/verdict", "incorporated route needs at least one selected relationship-set basis")

    instruments, fields = validate_documents(plan, routes, entities, gaps, collector)
    calculations = {row["id"]: row for row in plan.get("calculations", [])}
    affected_known: set[str] = set()
    for group in (facts, claims, routes, instruments, fields, calculations, seen_set_ids):
        duplicates = affected_known.intersection(group)
        if duplicates:
            collector.add("MATERIALS_GAP_PRESERVATION", "/materials_gaps",
                          f"ambiguous ids shared between record types: {sorted(duplicates)}")
        affected_known.update(group)

    for route_id, row in routes.items():
        if (row["verdict"] == "conditional") != row["unresolved"] or (row["unresolved"] and not row["gap_ids"]):
            collector.add("MATERIALS_GAP_PRESERVATION", f"/routes/{route_id}",
                          "a live conditional route must identify its gap; use checked_not_relevant for a rejected passage")
        for gap_id in row["gap_ids"]:
            if gap_id in gaps and route_id not in gaps[gap_id]["affected_ids"]:
                collector.add("MATERIALS_GAP_PRESERVATION", f"/routes/{route_id}/gap_ids", "gap must identify the affected route")
    for cid, row in calculations.items():
        ids = row.get("gap_ids", [])
        if bool(ids) != row.get("unresolved", False) or any(cid not in gaps.get(g, {}).get("affected_ids", []) for g in ids):
            collector.add("MATERIALS_GAP_PRESERVATION", f"/calculations/{cid}", "unresolved workings and their gaps must point to each other")

    affected = set()
    for gap_id, gap in gaps.items():
        path = f"/materials_gaps/{gap_id}/affected_ids"
        if not gap["affected_ids"]:
            collector.add("MATERIALS_GAP_PRESERVATION", path, "identify what the gap affects")
        for target in gap["affected_ids"]:
            affected.add(target)
            if target not in affected_known:
                collector.add("MATERIALS_GAP_PRESERVATION", path, f"gap points to unknown id {target!r}")
            linked = fields.get(target) or calculations.get(target)
            if linked and (not linked.get("unresolved") or gap_id not in linked.get("gap_ids", [])):
                collector.add("MATERIALS_GAP_PRESERVATION", path, "gap points to a finished or unlinked field")
    if rendering:
        for field, rows in (("facts", facts), ("claims", claims)):
            for key, row in rows.items():
                if row["disposition"] in GAP_DISPOSITIONS and key not in affected:
                    collector.add("MATERIALS_GAP_PRESERVATION", f"/{field}/{key}", "unresolved row needs its own affected-id link")
        for group in plan["route_relationship_sets"]:
            if group["selection_state"] == "unresolved" and not affected.intersection([group["id"], *group["route_ids"]]):
                collector.add("MATERIALS_GAP_PRESERVATION", "/route_relationship_sets", "an unresolved relationship needs a gap covering that set or route")

    # Every mandatory incorporated route contributes a specific final assertion.
    traces_by_route: dict[str, list[dict[str, Any]]] = {}
    for trace_id, entry in trace.items():
        route_id = entry.get("route_id")
        if route_id not in routes:
            collector.add("FINAL_ROUTE_TRACE", f"/final_trace/{trace_id}/route_id", f"unknown route {route_id!r}")
        traces_by_route.setdefault(str(route_id), []).append(entry)
    for route_id, route_item in routes.items():
        entries = traces_by_route.get(route_id, [])
        if len(entries) != 1:
            collector.add(
                "FINAL_ROUTE_TRACE",
                f"/routes/{route_id}",
                f"every incorporated, conditional, forbidden or checked route must have exactly one trace; found {len(entries)}",
            )
        elif entries[0].get("contribution") != route_item.get("unique_contribution"):
            collector.add("FINAL_ROUTE_TRACE", f"/final_trace/{entries[0].get('id')}/contribution", "trace must retain the route's unique contribution verbatim")

    authorization = plan.get("render_authorization", {})
    decision = authorization.get("decision")
    input_complete = authorization.get("input_complete")
    outcome = authorization.get("materials_outcome")
    has_input_gap = any(row["disposition"] == "input gap" for rows in (facts, claims) for row in rows.values())
    has_placeholders = bool(gaps)
    if input_complete is False and decision != "do_not_render":
        collector.add("RENDER_GATE", "/render_authorization/decision", "incomplete input cannot authorize rendering")
    if input_complete is False and not any(row["disposition"] == "input gap" for row in facts.values()):
        collector.add("RENDER_GATE", "/render_authorization/input_complete", "incomplete input must be represented by an input-gap fact")
    if has_input_gap and (input_complete is not False or decision != "do_not_render"):
        collector.add("RENDER_GATE", "/render_authorization", "input-gap disposition requires incomplete input and do-not-render")
    if outcome == "materials do not resolve" and decision != "do_not_render":
        collector.add("RENDER_GATE", "/render_authorization/decision", "unresolved materials cannot authorize rendering")
    if decision == "render" and (not input_complete or has_placeholders or outcome != "answerable"):
        collector.add("RENDER_GATE", "/render_authorization", "render requires complete input, answerable materials and no gaps/placeholders")
    if decision == "render_with_placeholders" and (
        not input_complete or not has_placeholders or outcome not in {"answerable with placeholders", "conditional answer", "partial course coverage"}
    ):
        collector.add("RENDER_GATE", "/render_authorization", "placeholder rendering requires complete input and an identified placeholder/conditional materials gap")
    if decision == "do_not_render" and input_complete and not has_input_gap and outcome != "materials do not resolve":
        collector.add("RENDER_GATE", "/render_authorization", "do-not-render requires an input gap or materials-do-not-resolve outcome")

    render_gate = plan.get("render_gate", {})
    if render_gate != {"status": "not_rendered", "validation_report": None}:
        collector.add("RENDER_GATE", "/render_gate", "RoutePlan must be validated before any answer is rendered")


def validate_gap_backing(
    item: dict[str, Any],
    path: str,
    gaps: dict[str, dict[str, Any]],
    collector: Collector,
) -> None:
    gap_ids = item.get("gap_ids", [])
    reference_ids(gap_ids, gaps, "MATERIALS_GAP_PRESERVATION", f"{path}/gap_ids", collector)
    for gap_id in gap_ids:
        if gap_id in gaps and item["id"] not in gaps[gap_id]["affected_ids"]:
            collector.add("MATERIALS_GAP_PRESERVATION", path, "gap must identify the affected document field")
    if gap_ids or item["unresolved"] or item["status"] in {"placeholder", "conditional"}:
        if not item["unresolved"] or item["status"] not in {"placeholder", "conditional"} or not gap_ids:
            collector.add("MATERIALS_GAP_PRESERVATION", path, "unresolved document/form point must be conditional or placeholder-backed")


def build_report(
    plan: dict[str, Any] | None,
    schema: dict[str, Any] | None,
    collector: Collector,
    exit_code: int,
    error: str | None = None,
) -> dict[str, Any]:
    issues = sorted(set(collector.issues))
    status = "ERROR" if exit_code == 2 else ("VALID" if exit_code == 0 else "INVALID")
    invariants = [
        {"code": code, "status": "FAIL" if code in collector.failed_invariants
         else "NOT_RUN" if exit_code == 2 or "SCHEMA" in collector.failed_invariants else "PASS"}
        for code in INVARIANT_CODES
    ]
    report: dict[str, Any] = {
        "report_version": REPORT_VERSION,
        "plan_id": plan.get("plan_id") if isinstance(plan, dict) else None,
        "status": status,
        "exit_code": exit_code,
        "schema_sha256": canonical_sha256(schema) if schema is not None else None,
        "plan_sha256": canonical_sha256(plan) if plan is not None else None,
        "render_authorization": plan.get("render_authorization") if isinstance(plan, dict) else None,
        "summary": {
            "critical_count": len(issues),
            "warning_count": 0,
        },
        "invariants": invariants,
        "issues": [issue.as_dict() for issue in issues],
    }
    if exit_code == 0 and plan["answer_unit"]["mode"] == "MCQ":
        unit = plan["answer_unit"]
        report["mcq_selection"] = ("withheld" if unit["selected_option"] is None else
                                   "best_available_practice" if "practice_choice" in unit else "strict")
    if exit_code == 0 and collector.mcq_blocker:
        report["mcq_blocker"] = collector.mcq_blocker
    if error is not None:
        report["error"] = error
    return report


def validate(plan: dict[str, Any], schema: dict[str, Any], source_root: Path = ROOT) -> tuple[dict[str, Any], int]:
    collector = Collector()
    if isinstance(plan, dict) and plan.get("schema_version") == "route-plan-v2":
        collector.schema("/schema_version", "create a fresh course plan using route-plan-v2.1; older plans cannot certify this answer")
    else:
        schema_walk(plan, schema, schema, "", collector)
    if not collector.issues:
        validate_invariants(plan, collector, source_root)
    exit_code = 0 if not collector.issues else 1
    return build_report(plan, schema, collector, exit_code), exit_code


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="RoutePlan JSON to validate")
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--source-root", type=Path, default=ROOT, help="root containing opened sources and SOURCE-MANIFEST.json")
    parser.add_argument("--output", type=Path, help="also write the deterministic report to this path")
    parser.add_argument("--compact", action="store_true", help="emit one-line JSON")
    args = parser.parse_args()

    plan: dict[str, Any] | None = None
    schema: dict[str, Any] | None = None
    collector = Collector()
    try:
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
        if not isinstance(schema, dict) or not isinstance(plan, dict):
            raise ValueError("schema and RoutePlan roots must be JSON objects")
        report, exit_code = validate(plan, schema, args.source_root.resolve())
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, ValueError) as error:
        exit_code = 2
        report = build_report(plan, schema, collector, exit_code, f"{type(error).__name__}: {error}")

    rendered = json.dumps(
        report,
        indent=None if args.compact else 2,
        sort_keys=True,
        ensure_ascii=True,
        separators=(",", ":") if args.compact else None,
    ) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    sys.stdout.write(rendered)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
