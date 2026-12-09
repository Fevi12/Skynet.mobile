"""Safety and status contract for newly registered SKYNET domain modules."""
import unittest

from skynet_core.module_registry import get_module


class DomainModuleRegistryTests(unittest.TestCase):
    def test_wearable_bridge_is_not_claimed_as_hardware_verified(self):
        module = get_module("wearable-bridge")
        self.assertIsNotNone(module)
        # A usable subset exists, but hardware and per-watch behavior are not verified.
        self.assertEqual(module["status"], "partial")
        scope = module["scope"].lower()
        self.assertIn("physical-device validation", scope)
        self.assertIn("unverified", scope)
        self.assertIn("per-watch attribution", scope)

    def test_drone_lab_is_simulation_first_and_not_flight_control(self):
        module = get_module("drone-robotics-lab")
        self.assertIsNotNone(module)
        self.assertEqual(module["status"], "partial")
        scope = module["scope"].lower()
        for required in ("offline", "csv flight-log analysis", "no flight-control"):
            self.assertIn(required, scope)

    def test_penetration_lab_is_authorization_gated(self):
        module = get_module("penetration-testing-lab")
        self.assertIsNotNone(module)
        self.assertEqual(module["status"], "foundation")
        scope = module["scope"].lower()
        for required in ("authorization-only", "exact-target", "no scanner", "no credential extraction", "no rat"):
            self.assertIn(required, scope)

    def test_simulation_worker_is_isolated_and_planned(self):
        module = get_module("simulation-worker")
        self.assertIsNotNone(module)
        self.assertEqual(module["status"], "planned")
        scope = module["scope"].lower()
        self.assertIn("network isolation", scope)
        self.assertIn("no access to production devices", scope)

    def test_audit_policy_is_not_misrepresented_as_implemented(self):
        module = get_module("audit-policy-engine")
        self.assertIsNotNone(module)
        self.assertEqual(module["status"], "planned")
        self.assertIn("revocation", module["scope"].lower())


if __name__ == "__main__":
    unittest.main()
