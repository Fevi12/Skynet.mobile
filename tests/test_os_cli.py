import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from skynet_core.os_cli import main


class SkynetOsCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = str(Path(self.tmp.name) / "private" / "adaptive.sqlite3")

    def run_cli(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(list(args))
        return code, json.loads(output.getvalue())

    def test_status_reports_real_module_registry_and_network_disabled(self):
        code, result = self.run_cli("status")
        self.assertEqual(code, 0)
        self.assertEqual(result["product"], "SKYNET")
        self.assertEqual(result["network_transport"], "disabled")
        self.assertIn("adaptive-core", {item["id"] for item in result["modules"]})

    def test_mesh_policy_is_default_deny(self):
        code, result = self.run_cli("mesh-policy")
        self.assertEqual(code, 0)
        self.assertEqual(result["default_policy"], "deny")
        self.assertFalse(result["public_listener_enabled"])
        self.assertFalse(result["remote_shell"])

    def test_adaptive_feedback_and_score_use_private_database(self):
        features = '{"relevance":0.9,"confidence":0.8,"freshness":0.7,"priority":0.6}'
        code, recorded = self.run_cli("adaptive", "feedback", "--features", features,
                                      "--rating", "0.9", "--db", self.db)
        self.assertEqual(code, 0)
        self.assertEqual(recorded["status"], "recorded")
        code, score = self.run_cli("adaptive", "score", "--features", features, "--db", self.db)
        self.assertEqual(code, 0)
        self.assertGreater(score["score"], 0)
        self.assertEqual(score["policy_version"], 1)
        self.assertTrue(Path(self.db).exists())

    def test_cli_rejects_invalid_feature_json(self):
        with self.assertRaises(ValueError):
            self.run_cli("adaptive", "score", "--features", "not-json", "--db", self.db)

    def test_adaptive_history_is_available(self):
        code, history = self.run_cli("adaptive", "history", "--db", self.db)
        self.assertEqual(code, 0)
        self.assertEqual(history[0]["version"], 1)


if __name__ == "__main__":
    unittest.main()
