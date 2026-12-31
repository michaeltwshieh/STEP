#!/usr/bin/env python3
"""Check a self-contained STEP Routing v2 exam package.

The package manifest is explicit about course identity, source counts and every
hashed source/workflow path.  This keeps a copied bot independent of the parent
workspace and makes accidental source drift visible.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[2]
MANIFEST_SCHEMA_V2 = "exam-routing-v2-source-manifest-v2"
REQUIRED_WORKFLOW_PATHS = {
    "AGENTS.md", "CLAUDE.md", "README.md", "Content.md", "routing-core.md",
    "section-a.md", "section-b.md", "SOURCE-MANIFEST.json", "submission-checklist.md",
    "routing-v2/schema/route-plan.schema.json", "routing-v2/scripts/check_package.py",
    "routing-v2/scripts/validate_route_plan.py", "routing-v2/scripts/isolation_harness.py",
    "routing-v2/tests/test_check_package.py", "routing-v2/tests/test_isolation_harness.py",
    "routing-v2/tests/test_validate_route_plan.py",
}
EXPECTED_WORKFLOW_PATHS = REQUIRED_WORKFLOW_PATHS - {"SOURCE-MANIFEST.json", "submission-checklist.md"}
DEVELOPMENT_PREFIXES = ("answers", "evaluation", "routing-v2/artifacts", "tmp")
MODULE_RE = re.compile(r"^Course-Manual-Module-(\d{2})-.+\.md$")
APPENDIX_RE = re.compile(r"^Appendix-[0-9]+[A-Za-z]?-.+\.md$")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def bundle_sha256(hashes: dict[str, str]) -> str:
    canonical = json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def under_prefix(relative: str, prefixes: Iterable[str]) -> bool:
    return any(relative == prefix or relative.startswith(f"{prefix}/") for prefix in prefixes)


def load_hash_map(manifest: dict[str, Any], key: str, failures: list[str]) -> dict[str, str]:
    value = manifest.get(key)
    if not isinstance(value, dict):
        failures.append(f"SOURCE-MANIFEST.json {key} entry must be an object")
        return {}
    result: dict[str, str] = {}
    for relative, expected in value.items():
        if not isinstance(relative, str) or not isinstance(expected, str):
            failures.append(f"SOURCE-MANIFEST.json {key} must map path strings to hash strings")
        else:
            result[relative] = expected
    return result


def validate_hashes(root: Path, registered: dict[str, str], label: str, failures: list[str]) -> dict[str, str]:
    actual: dict[str, str] = {}
    for relative, expected in sorted(registered.items()):
        virtual = PurePosixPath(relative)
        if not relative or virtual.is_absolute() or ".." in virtual.parts or "\\" in relative:
            failures.append(f"{label} path is unsafe: {relative!r}")
            continue
        path = root / Path(*virtual.parts)
        try:
            path.resolve().relative_to(root)
        except ValueError:
            failures.append(f"{label} path escapes package root: {relative!r}")
            continue
        if not path.is_file() or path.is_symlink():
            failures.append(f"{label} file missing or not a regular file: {relative}")
            continue
        observed = sha256(path)
        actual[relative] = observed
        if observed != expected:
            failures.append(f"{label} hash changed: {relative}")
    return actual


def source_inventory(root: Path, manifest: dict[str, Any], failures: list[str]) -> tuple[set[str], list[str], list[str]]:
    modules = sorted(path.name for path in root.iterdir() if path.is_file() and MODULE_RE.fullmatch(path.name))
    appendices = sorted(path.name for path in root.iterdir() if path.is_file() and APPENDIX_RE.fullmatch(path.name))
    module_count = manifest.get("module_count")
    appendix_count = manifest.get("appendix_count")
    if not isinstance(module_count, int) or module_count < 1:
        failures.append("SOURCE-MANIFEST.json module_count must be a positive integer")
        module_count = len(modules)
    if not isinstance(appendix_count, int) or appendix_count < 0:
        failures.append("SOURCE-MANIFEST.json appendix_count must be a non-negative integer")
        appendix_count = len(appendices)
    if len(modules) != module_count:
        failures.append(f"expected {module_count} modules, found {len(modules)}")
    if len(appendices) != appendix_count:
        failures.append(f"expected {appendix_count} appendices, found {len(appendices)}")
    expected_numbers = [f"{number:02d}" for number in range(1, module_count + 1)]
    module_numbers = sorted(MODULE_RE.fullmatch(path).group(1) for path in modules)
    if module_numbers != expected_numbers:
        failures.append("module numbering is not contiguous")
    if list(root.glob("Syllabus-Module-*.md")) or (root/"figures").exists():
        failures.append("runtime requires one whole syllabus and no figures directory")
    return set(modules) | set(appendices) | {"Syllabus.md"}, modules, appendices


def check_package(root: Path = ROOT, allow_development_artifacts: bool = False) -> dict[str, Any]:
    root = root.resolve()
    failures: list[str] = []
    try:
        manifest = json.loads((root / "SOURCE-MANIFEST.json").read_text(encoding="utf-8"))
        if not isinstance(manifest, dict):
            raise ValueError("top-level value is not an object")
    except (OSError, json.JSONDecodeError, ValueError) as error:
        failures.append(f"SOURCE-MANIFEST.json unavailable: {error}")
        manifest = {}
    if manifest.get("schema") != MANIFEST_SCHEMA_V2:
        failures.append(f"unsupported SOURCE-MANIFEST.json schema: {manifest.get('schema')!r}")
    if manifest.get("course") != 'STEP Advanced Certificate in Principles of International Taxation, AML and Compliance (International)':
        failures.append("incorrect or missing course identity for CLI35")
    exam_code = manifest.get("exam_code")
    if exam_code != "CLI35":
        failures.append("SOURCE-MANIFEST.json exam_code must be CLI35")
    else:
        expected_config = (11, 6, False)
        if manifest.get("module_count") != expected_config[0]:
            failures.append(f"{exam_code} requires module_count={expected_config[0]}")
        if manifest.get("appendix_count") != expected_config[1]:
            failures.append(f"{exam_code} requires appendix_count={expected_config[1]}")
        if manifest.get("has_introduction") != expected_config[2]:
            failures.append(f"{exam_code} requires has_introduction={expected_config[2]}")
    expected_sources, modules, appendices = source_inventory(root, manifest, failures)
    labels = {name.split("-")[1] for name in appendices}
    if labels != set("123456"):
        failures.append("answer package must contain exactly Appendices 1–6")
    if not (root / "Syllabus.md").is_file():
        failures.append("Syllabus.md is missing")
    try:
        content = (root / "Content.md").read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        failures.append(f"Content.md unavailable: {error}")
        content = ""
    if re.search(r"(?i)Appendix-[78]-|Solutions to (?:FATCA|CRS) Case Studies", content):
        failures.append("Content.md exposes a solution route")
    if re.search(r"figures/|Syllabus-Module-|Course-Manual-Introduction\.md",content):
        failures.append("stale source references in Content.md")
    module_refs = re.findall(r"^File: `([^`]+)`$", content, flags=re.MULTILINE)
    appendix_refs = re.findall(r"^\s*-\s+\*\*Appendix\b[^`]*`(Appendix-[^`]+\.md)`", content, flags=re.MULTILINE)
    for label, relative in re.findall(r"^- \*\*Appendix (\w+)\*\*[^\n`]*`([^`]+)`",content,re.MULTILINE):
        if not relative.startswith(f"Appendix-{label}-"):
            failures.append(f"wrong registry path for Appendix {label}: {relative}")
    for label, relative in re.findall(r"^### Module (\d+) [^\n]+\n+File: `([^`]+)`",content,re.MULTILINE):
        if not relative.startswith(f"Course-Manual-Module-{label.zfill(2)}-"):
            failures.append(f"wrong registry path for Module {label}: {relative}")
    if len(module_refs) != len(modules) or len(set(module_refs)) != len(modules):
        failures.append(f"Content.md does not contain {len(modules)} unique module registry paths")
    if len(appendix_refs) != len(appendices) or len(set(appendix_refs)) != len(appendices):
        failures.append(f"Content.md does not contain {len(appendices)} unique appendix registry paths")
    for relative in [*module_refs, *appendix_refs]:
        if not (root / relative).is_file():
            failures.append(f"unresolved Content.md source path: {relative}")
    if set(module_refs) != set(modules):
        failures.append(f"filesystem module set differs from Content.md registry: filesystem_only={sorted(set(modules)-set(module_refs))}, registry_only={sorted(set(module_refs)-set(modules))}")
    if set(appendix_refs) != set(appendices):
        failures.append(f"filesystem appendix set differs from Content.md registry: filesystem_only={sorted(set(appendices)-set(appendix_refs))}, registry_only={sorted(set(appendix_refs)-set(appendices))}")

    source_files = load_hash_map(manifest, "files", failures)
    expected_sources |= {"submission-checklist.md"}
    if set(source_files) != expected_sources:
        failures.append(f"manifest source paths differ from package sources: missing={sorted(expected_sources-set(source_files))}, extra={sorted(set(source_files)-expected_sources)}")
    actual_sources = validate_hashes(root, source_files, "source", failures)
    source_bundle = bundle_sha256(actual_sources)
    if source_bundle != manifest.get("bundle_sha256"):
        failures.append("immutable source bundle hash changed")

    workflow_files = load_hash_map(manifest, "workflow_files", failures)
    if set(workflow_files) != EXPECTED_WORKFLOW_PATHS:
        failures.append(f"manifest workflow paths differ from required workflow paths: missing={sorted(EXPECTED_WORKFLOW_PATHS-set(workflow_files))}, extra={sorted(set(workflow_files)-EXPECTED_WORKFLOW_PATHS)}")
    overlap = sorted(set(source_files) & set(workflow_files))
    if overlap:
        failures.append(f"source and workflow manifest paths overlap: {overlap}")
    artifacts = sorted(path for path in workflow_files if under_prefix(path, DEVELOPMENT_PREFIXES))
    if artifacts:
        failures.append(f"workflow manifest contains development artifact paths: {artifacts}")
    actual_workflow = validate_hashes(root, workflow_files, "workflow", failures)
    workflow_bundle = bundle_sha256(actual_workflow)
    if workflow_bundle != manifest.get("workflow_bundle_sha256"):
        failures.append("workflow bundle hash changed")

    symlinks = sorted(path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_symlink())
    if symlinks:
        failures.append(f"package contains symlinks: {symlinks}")
    permitted = REQUIRED_WORKFLOW_PATHS | expected_sources | set(workflow_files)
    actual_files = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file() and path.name != ".DS_Store" and not path.is_symlink()}
    dev = sorted(path for path in actual_files if under_prefix(path, DEVELOPMENT_PREFIXES))
    if dev and not allow_development_artifacts:
        failures.append(f"package contains development artifacts forbidden in clean-distribution mode: {dev}")
    unexpected = actual_files - permitted
    if allow_development_artifacts:
        unexpected = {path for path in unexpected if not under_prefix(path, DEVELOPMENT_PREFIXES)}
    if unexpected:
        failures.append(f"package contains unregistered files or answer artifacts: {sorted(unexpected)}")
    return {"status": "PASS" if not failures else "FAIL", "mode": "development" if allow_development_artifacts else "clean-distribution", "inventory": {"modules": len(modules), "appendices": len(appendices), "source_hashes": len(actual_sources), "workflow_files": len(actual_workflow)}, "content_registry": {"modules": len(module_refs), "appendices": len(appendix_refs)}, "bundle_sha256": source_bundle, "workflow_bundle_sha256": workflow_bundle, "failures": failures}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-development-artifacts", action="store_true")
    args = parser.parse_args(argv)
    result = check_package(ROOT, args.allow_development_artifacts)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
