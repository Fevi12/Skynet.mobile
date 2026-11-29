"""Read-only SKYNET module registry; standard-library only."""
from __future__ import annotations
import json
from pathlib import Path

REGISTRY_PATH = Path(__file__).with_name("module_registry.json")


def load_registry(path: Path = REGISTRY_PATH) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or not isinstance(data.get("modules"), list):
        raise ValueError("Unsupported or invalid SKYNET module registry")
    seen = set()
    for item in data["modules"]:
        module_id = item.get("id")
        if not module_id or module_id in seen:
            raise ValueError("Module IDs must be non-empty and unique")
        seen.add(module_id)
        if item.get("status") not in {"present", "partial", "foundation", "planned"}:
            raise ValueError(f"Invalid status for module: {module_id}")
    return data


def get_module(module_id: str, path: Path = REGISTRY_PATH) -> dict | None:
    return next((m for m in load_registry(path)["modules"] if m["id"] == module_id), None)


def list_modules(path: Path = REGISTRY_PATH) -> list[dict]:
    return load_registry(path)["modules"]
