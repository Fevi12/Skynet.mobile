import tempfile
import unittest
from pathlib import Path
from skynet_core.case_manager import CaseManager

class CaseManagerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.manager=CaseManager(Path(self.tmp.name)/"cases.sqlite3")
        self.addCleanup(self.manager.close)

    def test_create_note_status_and_history(self):
        case=self.manager.create_case("Suspicious login",severity="high")
        self.assertTrue(case["case_id"].startswith("SKY-"))
        self.manager.add_note(case["case_id"],"Reviewed local authentication log.")
        updated=self.manager.set_status(case["case_id"],"investigating")
        self.assertEqual(updated["status"],"investigating")
        self.assertEqual(len(updated["events"]),3)
        self.assertTrue(self.manager.verify_audit_chain()["valid"])

    def test_rejects_invalid_values(self):
        with self.assertRaises(ValueError): self.manager.create_case(" ")
        with self.assertRaises(ValueError): self.manager.create_case("Valid",severity="urgent")
        with self.assertRaises(ValueError): self.manager.set_status("SKY-NOTFOUND","closed")

    def test_indicator_link_is_case_scoped_and_audited(self):
        case=self.manager.create_case("IOC review")
        linked=self.manager.link_indicator(case["case_id"],"domain","example.org",source_note="training data")
        self.assertEqual(linked["value"],"example.org")
        detail=self.manager.get_case(case["case_id"])
        self.assertEqual(len(detail["indicators"]),1)
        self.assertEqual(detail["events"][-1]["event_type"],"indicator_linked")
        with self.assertRaises(ValueError): self.manager.link_indicator(case["case_id"],"domain","not a valid domain")
        with self.assertRaises(ValueError): self.manager.link_indicator(case["case_id"],"ipv4","example.org")

    def test_audit_chain_detects_tampering(self):
        case=self.manager.create_case("Audit check")
        self.manager.add_note(case["case_id"],"Original note")
        self.assertTrue(self.manager.verify_audit_chain()["valid"])
        with self.manager.db:
            self.manager.db.execute("UPDATE case_events SET detail='altered' WHERE event_id=2")
        result=self.manager.verify_audit_chain()
        self.assertFalse(result["valid"])
        self.assertEqual(result["failed_event_id"],2)

    def test_severity_change_is_audited(self):
        case=self.manager.create_case("Severity review")
        updated=self.manager.set_severity(case["case_id"],"critical")
        self.assertEqual(updated["severity"],"critical")
        self.assertEqual(updated["events"][-1]["event_type"],"severity_changed")
        self.assertTrue(self.manager.verify_audit_chain()["valid"])

    def test_list_limit_is_bounded(self):
        with self.assertRaises(ValueError): self.manager.list_cases(limit=501)

if __name__=="__main__": unittest.main()
