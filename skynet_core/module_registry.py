"""Read-only SKYNET module registry; standard-library only."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REGISTRY_PATH = Path(__file__).with_name("module_registry.json")
VALID_STATUSES = {"present", "partial", "foundation", "planned"}


def load_registry(path: Path = REGISTRY_PATH) -> dict[str, Any]:
    """Load and validate the machine-readable module registry."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int:
        raise ValueError("Unsupported or invalid SKYNET module registry")
    if data["schema_version"] != 1 or not isinstance(data.get("modules"), list):
        raise ValueError("Unsupported or invalid SKYNET module registry")

    seen: set[str] = set()
    for index, item in enumerate(data["modules"]):
        if not isinstance(item, dict):
            raise ValueError(f"Module at index {index} must be an object")
        module_id = item.get("id")
        if not isinstance(module_id, str) or not module_id.strip():
            raise ValueError(f"Module at index {index} has an invalid ID")
        if module_id in seen:
            raise ValueError(f"Duplicate module ID: {module_id}")
        seen.add(module_id)

        if item.get("status") not in VALID_STATUSES:
            raise ValueError(f"Invalid status for module: {module_id}")
        for field in ("name", "scope"):
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Module {module_id} requires a non-empty {field}")

    return data


def get_module(module_id: str, path: Path = REGISTRY_PATH) -> dict[str, Any] | None:
    """Return one module by ID, or None when it is not registered."""
    return next((m for m in load_registry(path)["modules"] if m["id"] == module_id), None)


def list_modules(path: Path = REGISTRY_PATH) -> list[dict[str, Any]]:
    """Return all validated modules in registry order."""
    return load_registry(path)["modules"]
