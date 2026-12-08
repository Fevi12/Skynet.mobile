import unittest

from skynet_core.evolution_lab import (
    LearningProposal, Outcome, evaluate, evaluation_json,
)


def outcomes(value, count=6):
    return tuple(Outcome(value, f"holdout-{i}") for i in range(count))


class EvolutionLabTests(unittest.TestCase):
    def proposal(self, **changes):
        values = dict(
            proposal_id="ranking-001",
            summary="Tune retrieval ranking from reviewed feedback",
            target="retrieval.ranking",
            changed_paths=("skynet_core/retrieval/ranker.py",),
            baseline=outcomes(0.70),
            candidate=outcomes(0.76),
            feedback_count=3,
        )
        values.update(changes)
        return LearningProposal(**values)

    def test_good_candidate_is_only_ready_for_human_review(self):
        result = evaluate(self.proposal())
        self.assertEqual(result.decision, "ready_for_review")
        self.assertTrue(result.requires_human_review)

    def test_security_policy_change_is_rejected(self):
        result = evaluate(self.proposal(changed_paths=("security/policy.json",)))
        self.assertEqual(result.decision, "rejected")

    def test_key_material_is_protected(self):
        result = evaluate(self.proposal(changed_paths=("release/private.pem",)))
        self.assertEqual(result.decision, "rejected")

    def test_insufficient_holdout_is_not_promoted(self):
        result = evaluate(self.proposal(candidate=outcomes(0.99, 2)))
        self.assertEqual(result.decision, "insufficient_evidence")

    def test_feedback_is_required(self):
        result = evaluate(self.proposal(feedback_count=0))
        self.assertEqual(result.decision, "needs_feedback")

    def test_no_improvement_is_not_promoted(self):
        result = evaluate(self.proposal(candidate=outcomes(0.69)))
        self.assertEqual(result.decision, "not_improved")

    def test_non_finite_scores_are_rejected(self):
        with self.assertRaises(ValueError):
            Outcome(float("nan"))

    def test_json_audit_record_is_stable(self):
        result = evaluate(self.proposal())
        self.assertIn('"decision":"ready_for_review"', evaluation_json(result))


if __name__ == "__main__":
    unittest.main()
