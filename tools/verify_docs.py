#!/usr/bin/env python3
"""Validate SKYNET's published module snapshot against its source registry."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "skynet_core" / "module_registry.json"
SNAPSHOT = ROOT / "docs" / "skynet-status.json"
ALLOWED_STATUSES = {"present", "partial", "foundation", "planned"}
REQUIRED_FIELDS = {"id", "name", "status", "scope"}


def load_json(path: Path) -> dict:
    try:
        with path.open("r", encoding="utf-8") as stream:
            value = json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.relative_to(ROOT)}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path.relative_to(ROOT)} must contain a JSON object")
    return value


def validate_modules(document: dict, label: str) -> dict[str, dict]:
    modules = document.get("modules")
    if not isinstance(modules, list) or not modules:
        raise ValueError(f"{label}: modules must be a non-empty array")

    indexed: dict[str, dict] = {}
    for position, module in enumerate(modules):
        if not isinstance(module, dict):
            raise ValueError(f"{label}: modules[{position}] must be an object")
        missing = REQUIRED_FIELDS - module.keys()
        if missing:
            raise ValueError(f"{label}: modules[{position}] missing {sorted(missing)}")
        module_id = module["id"]
        if not isinstance(module_id, str) or not module_id.strip():
            raise ValueError(f"{label}: modules[{position}] has an invalid id")
        if module_id in indexed:
            raise ValueError(f"{label}: duplicate module id {module_id!r}")
        if module["status"] not in ALLOWED_STATUSES:
            raise ValueError(f"{label}: unsupported status for {module_id!r}: {module['status']!r}")
        if not all(isinstance(module[field], str) and module[field].strip()
                   for field in ("name", "scope")):
            raise ValueError(f"{label}: {module_id!r} needs a non-empty name and scope")
        indexed[module_id] = module
    return indexed


def main() -> int:
    registry = load_json(REGISTRY)
    snapshot = load_json(SNAPSHOT)

    for label, document in (("registry", registry), ("public snapshot", snapshot)):
        if document.get("schema_version") != 1:
            raise ValueError(f"{label}: unsupported schema_version")
        if not isinstance(document.get("release"), str) or not document["release"].strip():
            raise ValueError(f"{label}: release must be a non-empty string")

    if registry["release"] != snapshot["release"]:
        raise ValueError("registry and public snapshot release labels differ")

    source = validate_modules(registry, "registry")
    published = validate_modules(snapshot, "public snapshot")
    if source.keys() != published.keys():
        missing = sorted(source.keys() - published.keys())
        extra = sorted(published.keys() - source.keys())
        raise ValueError(f"module IDs differ; missing={missing}, extra={extra}")

    differences = [
        module_id for module_id in sorted(source)
        if source[module_id] != published[module_id]
    ]
    if differences:
        raise ValueError("public snapshot is stale or altered for: " + ", ".join(differences))

    if snapshot.get("live_device_telemetry") is not False:
        raise ValueError("public snapshot must explicitly declare live_device_telemetry=false")

    print(f"SKYNET docs validation passed: {len(source)} modules; registry and public snapshot match.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
