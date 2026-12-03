"""Tests for SKYNET's read-only module registry."""
import json
import tempfile
import unittest
from pathlib import Path

from skynet_core.module_registry import get_module, list_modules, load_registry


class ModuleRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.path = Path(self.temp_dir.name) / "registry.json"
        self.valid = {
            "schema_version": 1,
            "release": "test",
            "modules": [
                {"id": "core", "name": "Assistant Core", "status": "present", "scope": "Local routing"}
            ],
        }
        self.write(self.valid)

    def write(self, data):
        self.path.write_text(json.dumps(data), encoding="utf-8")

    def test_load_registry_returns_valid_document(self):
        self.assertEqual(load_registry(self.path)["release"], "test")

    def test_get_module_returns_matching_module(self):
        self.assertEqual(get_module("core", self.path)["name"], "Assistant Core")
        self.assertIsNone(get_module("missing", self.path))

    def test_list_modules_preserves_registry_order(self):
        self.assertEqual([m["id"] for m in list_modules(self.path)], ["core"])

    def test_rejects_unsupported_schema(self):
        self.valid["schema_version"] = 2
        self.write(self.valid)
        with self.assertRaises(ValueError):
            load_registry(self.path)

    def test_rejects_duplicate_ids(self):
        self.valid["modules"].append(dict(self.valid["modules"][0]))
        self.write(self.valid)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_registry(self.path)

    def test_rejects_non_object_module(self):
        self.valid["modules"] = ["not-an-object"]
        self.write(self.valid)
        with self.assertRaises(ValueError):
            load_registry(self.path)

    def test_rejects_invalid_status(self):
        self.valid["modules"][0]["status"] = "implemented-maybe"
        self.write(self.valid)
        with self.assertRaisesRegex(ValueError, "Invalid status"):
            load_registry(self.path)

    def test_rejects_missing_scope(self):
        del self.valid["modules"][0]["scope"]
        self.write(self.valid)
        with self.assertRaisesRegex(ValueError, "scope"):
            load_registry(self.path)


if __name__ == "__main__":
    unittest.main()
