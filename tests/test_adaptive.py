import tempfile, unittest
from pathlib import Path
from skynet_core.adaptive import AdaptivePolicy

class AdaptivePolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.policy=AdaptivePolicy(str(Path(self.tmp.name)/"adaptive.sqlite3")); self.addCleanup(self.policy.close)
    def features(self,relevance=1.0,confidence=0.0,freshness=0.0,priority=0.0):
        return {"relevance":relevance,"confidence":confidence,"freshness":freshness,"priority":priority}
    def test_initial_policy_is_transparent_and_normalized(self):
        state=self.policy.status(); self.assertEqual(state["version"],1)
        self.assertAlmostEqual(sum(state["weights"].values()),1.0)
        self.assertFalse(state["code_mutation"]); self.assertTrue(state["approval_required_for_promotion"])
    def test_score_is_deterministic_and_versioned(self):
        result=self.policy.score(self.features()); self.assertEqual(result["policy_version"],1)
        self.assertEqual(result["score"],.25)
    def test_rejects_invalid_features_and_feedback(self):
        with self.assertRaises(ValueError): self.policy.score({"relevance":1})
        for value in (True,float("nan"),-.1,1.1):
            with self.assertRaises(ValueError): self.policy.record_feedback(self.features(),value)
    def test_requires_minimum_feedback(self):
        for _ in range(4): self.policy.record_feedback(self.features(),1.0)
        self.assertEqual(self.policy.propose_update()["status"],"insufficient_feedback")
        self.assertEqual(self.policy.status()["version"],1)
    def test_reviewed_learning_and_rollback(self):
        for _ in range(12): self.policy.record_feedback(self.features(),1.0)
        proposal=self.policy.propose_update()
        self.assertEqual(proposal["status"],"pending_review")
        self.assertLess(proposal["candidate_loss"],proposal["baseline_loss"])
        self.assertEqual(self.policy.status()["version"],1)
        updated=self.policy.approve(proposal["proposal_id"],reviewer="owner")
        self.assertEqual(updated["version"],2); self.assertGreater(updated["weights"]["relevance"],.25)
        rolled=self.policy.rollback(1,reviewer="owner")
        self.assertEqual(rolled["version"],3); self.assertAlmostEqual(rolled["weights"]["relevance"],.25)
    def test_reject_prevents_promotion(self):
        for _ in range(12): self.policy.record_feedback(self.features(),1.0)
        proposal=self.policy.propose_update()
        if proposal["status"]=="pending_review":
            self.policy.reject(proposal["proposal_id"],reviewer="owner")
            with self.assertRaises(ValueError): self.policy.approve(proposal["proposal_id"],reviewer="owner")
        self.assertEqual(self.policy.status()["version"],1)
    def test_feedback_and_policy_history_are_append_only(self):
        self.policy.record_feedback(self.features(),0.5)
        with self.assertRaisesRegex(Exception,"append-only"):
            self.policy.db.execute("UPDATE adaptive_feedback SET rating=0 WHERE feedback_id=1")
        with self.assertRaisesRegex(Exception,"immutable"):
            self.policy.db.execute("UPDATE adaptive_versions SET reviewer='tampered' WHERE version=1")
    def test_stale_proposal_cannot_overwrite_newer_policy(self):
        for _ in range(12): self.policy.record_feedback(self.features(),1.0)
        first=self.policy.propose_update(); second=self.policy.propose_update()
        self.policy.approve(first["proposal_id"],reviewer="owner")
        with self.assertRaisesRegex(ValueError,"stale"): self.policy.approve(second["proposal_id"],reviewer="owner")
        self.assertEqual(self.policy.status()["version"],2)
if __name__=="__main__": unittest.main()
