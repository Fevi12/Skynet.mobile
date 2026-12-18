import json
import unittest
from pathlib import Path


class SharedApiContractTests(unittest.TestCase):
    def test_shared_api_contract_has_expected_clients_and_safety_gates(self):
        path = (Path(__file__).resolve().parents[1]
                / "schemas" / "skynet-api-v1.openapi.json")
        spec = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(spec["info"]["version"], "1.0.0")
        self.assertEqual(spec["servers"], [],
                         "A deployment URL must not be invented before hosting exists")
        paths = spec["paths"]
        for required in (
            "/v1/health", "/v1/ready", "/v1/devices",
            "/v1/devices/enroll", "/v1/devices/{device_id}/revoke",
            "/v1/sync/push", "/v1/sync/pull", "/v1/conversations",
            "/v1/conversations/{conversation_id}/messages",
            "/v1/me/export", "/v1/me/data",
        ):
            self.assertIn(required, paths)
        self.assertEqual(
            paths["/v1/sync/push"]["post"]["requestBody"]["content"]
            ["application/json"]["schema"]["$ref"],
            "./sync-envelope-v1.schema.json",
        )

    def test_browser_and_device_auth_are_not_shared_static_tokens(self):
        schemes = json.loads(
            (Path(__file__).resolve().parents[1]
             / "schemas" / "skynet-api-v1.openapi.json").read_text(
                 encoding="utf-8")
        )["components"]["securitySchemes"]
        self.assertEqual(schemes["apiSession"]["in"], "cookie")
        self.assertEqual(schemes["apiSession"]["name"], "skynet_session")
        self.assertEqual(schemes["csrfToken"]["in"], "header")
        self.assertEqual(schemes["deviceBearer"]["scheme"], "bearer")
        self.assertIn("Short-lived", schemes["deviceBearer"]["description"])
        self.assertIn("Never a shared static token",
                      schemes["deviceBearer"]["description"])

    def test_provider_and_hive_context_require_separate_consent(self):
        spec = json.loads(
            (Path(__file__).resolve().parents[1]
             / "schemas" / "skynet-api-v1.openapi.json").read_text(
                 encoding="utf-8")
        )
        schema = spec["paths"][
            "/v1/conversations/{conversation_id}/messages"
        ]["post"]["requestBody"]["content"]["application/json"]["schema"]
        consent = schema["properties"]["consent"]
        self.assertEqual(consent["properties"]["provider_consent"]["default"], False)
        self.assertEqual(consent["properties"]["hive_context_consent"]["default"], False)
        self.assertEqual(len(consent["allOf"]), 2)
        self.assertEqual(
            consent["allOf"][0]["then"]["properties"]["provider_consent"]["const"],
            True,
        )
        self.assertEqual(
            consent["allOf"][1]["then"]["properties"]["hive_context_consent"]["const"],
            True,
        )

    def test_user_data_endpoints_require_browser_session_and_csrf(self):
        spec = json.loads(
            (Path(__file__).resolve().parents[1]
             / "schemas" / "skynet-api-v1.openapi.json").read_text(
                 encoding="utf-8")
        )
        for path in ("/v1/devices/enroll", "/v1/devices/{device_id}/revoke",
                     "/v1/me/export", "/v1/me/data"):
            operations = spec["paths"][path]
            operation = operations.get("post") or operations.get("delete")
            self.assertEqual(
                operation["security"],
                [{"apiSession": [], "csrfToken": []}],
            )


if __name__ == "__main__":
    unittest.main()
