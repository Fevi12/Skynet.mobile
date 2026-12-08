import tempfile
import unittest
from pathlib import Path

from skynet_core.threat_intel import ThreatIntelStore, normalize_indicator

class ThreatIntelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = ThreatIntelStore(Path(self.tmp.name) / "ti.sqlite3")
        self.addCleanup(self.store.close)

    def test_normalizes_ipv4_domain_and_hash(self):
        self.assertEqual(normalize_indicator("ipv4","192.0.2.1"),"192.0.2.1")
        self.assertEqual(normalize_indicator("domain","EXAMPLE.COM."),"example.com")
        self.assertEqual(normalize_indicator("sha256","A"*64),"a"*64)

    def test_rejects_mismatched_or_invalid_indicators(self):
        for kind,value in (("ipv4","example.com"),("ipv6","192.0.2.1"),
                           ("sha256","xyz"),("domain","not a domain")):
            with self.subTest(kind=kind,value=value), self.assertRaises(ValueError):
                normalize_indicator(kind,value)

    def test_add_search_and_provenance(self):
        row=self.store.add("domain","EXAMPLE.COM",source="analyst-note",
                           confidence=85,tlp="amber",note="test evidence")
        self.assertEqual(row["value"],"example.com")
        self.assertEqual(row["source"],"analyst-note")
        hits=self.store.search("example")
        self.assertEqual(len(hits),1)
        self.assertEqual(hits[0]["confidence"],85)

    def test_same_source_updates_instead_of_duplicate(self):
        self.store.add("ipv4","192.0.2.2",source="feed",confidence=40)
        self.store.add("ipv4","192.0.2.2",source="feed",confidence=90)
        self.assertEqual(self.store.stats()["total"],1)
        self.assertEqual(self.store.search("192.0.2.2")[0]["confidence"],90)

    def test_distinct_sources_remain_separate(self):
        self.store.add("ipv4","192.0.2.3",source="source-a")
        self.store.add("ipv4","192.0.2.3",source="source-b")
        self.assertEqual(self.store.stats()["total"],2)

    def test_rejects_bad_confidence_tlp_and_naive_time(self):
        with self.assertRaises(ValueError):
            self.store.add("domain","example.com",source="x",confidence=True)
        with self.assertRaises(ValueError):
            self.store.add("domain","example.com",source="x",tlp="secret")
        with self.assertRaises(ValueError):
            self.store.add("domain","example.com",source="x",first_seen="2026-12-08T12:00:00")

    def test_search_limit_is_bounded(self):
        with self.assertRaises(ValueError):
            self.store.search("x",limit=201)

if __name__ == "__main__":
    unittest.main()
