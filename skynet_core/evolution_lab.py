"""SKYNET Evolution Lab: evaluate learning proposals without self-deploying code.

This module is deliberately deterministic and standard-library-only. It scores
measured outcomes, rejects protected-surface changes, and returns a review
decision. It never executes candidate code, edits production files, or deploys.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable
import json
import math


PROTECTED_PATH_PREFIXES = (
    "security/",
    "permissions/",
    "secrets/",
    "keys/",
    "approval/",
    "signing/",
    "network_exposure/",
)
PROTECTED_FILES = {
    "security_policy",
    "permission_policy",
    "approval_policy",
    "release_signing",
    "secret_store",
}


@dataclass(frozen=True)
class Outcome:
    """One measured evaluation result; higher scores are better."""
    score: float
    sample_id: str = ""

    def __post_init__(self) -> None:
        if not math.isfinite(self.score):
            raise ValueError("Outcome score must be finite.")


@dataclass(frozen=True)
class LearningProposal:
    proposal_id: str
    summary: str
    target: str
    changed_paths: tuple[str, ...]
    baseline: tuple[Outcome, ...]
    candidate: tuple[Outcome, ...]
    feedback_count: int = 0


@dataclass(frozen=True)
class Evaluation:
    proposal_id: str
    decision: str
    reason: str
    baseline_mean: float
    candidate_mean: float
    improvement: float
    sample_count: int
    requires_human_review: bool = True

    def to_dict(self) -> dict:
        return asdict(self)


def _mean(values: Iterable[Outcome]) -> float:
    rows = tuple(values)
    if not rows:
        raise ValueError("At least one outcome is required.")
    return sum(row.score for row in rows) / len(rows)


def _protected(paths: Iterable[str]) -> bool:
    for raw in paths:
        path = raw.replace("\\", "/").lstrip("/").lower()
        if path in PROTECTED_FILES:
            return True
        if any(path.startswith(prefix) for prefix in PROTECTED_PATH_PREFIXES):
            return True
        if path.endswith((".pem", ".key", ".p12", ".keystore")):
            return True
    return False


def evaluate(
    proposal: LearningProposal,
    *,
    minimum_improvement: float = 0.02,
    minimum_samples: int = 5,
    minimum_feedback: int = 1,
) -> Evaluation:
    """Return a conservative recommendation; never performs the promotion."""
    if not proposal.proposal_id.strip() or not proposal.summary.strip():
        raise ValueError("Proposal ID and summary are required.")
    if not 0 <= minimum_improvement < 1:
        raise ValueError("minimum_improvement must be in [0, 1).")
    if minimum_samples < 2 or minimum_feedback < 0:
        raise ValueError("Invalid evaluation thresholds.")
    if _protected(proposal.changed_paths):
        return Evaluation(
            proposal.proposal_id, "rejected",
            "Proposal touches a protected security, permission, secret, approval or signing surface.",
            0.0, 0.0, 0.0, 0,
        )
    if len(proposal.baseline) < minimum_samples or len(proposal.candidate) < minimum_samples:
        return Evaluation(
            proposal.proposal_id, "insufficient_evidence",
            "Not enough baseline and candidate holdout outcomes.",
            _mean(proposal.baseline) if proposal.baseline else 0.0,
            _mean(proposal.candidate) if proposal.candidate else 0.0,
            0.0, min(len(proposal.baseline), len(proposal.candidate)),
        )
    if proposal.feedback_count < minimum_feedback:
        return Evaluation(
            proposal.proposal_id, "needs_feedback",
            "A scoped, attributable feedback signal is required.",
            _mean(proposal.baseline), _mean(proposal.candidate), 0.0,
            min(len(proposal.baseline), len(proposal.candidate)),
        )

    baseline = _mean(proposal.baseline)
    candidate = _mean(proposal.candidate)
    improvement = candidate - baseline
    passed = improvement >= minimum_improvement
    return Evaluation(
        proposal.proposal_id,
        "ready_for_review" if passed else "not_improved",
        "Holdout threshold passed; human review is still required." if passed
        else "Candidate did not meet the minimum holdout improvement.",
        baseline, candidate, improvement,
        min(len(proposal.baseline), len(proposal.candidate)),
    )


def evaluation_json(result: Evaluation) -> str:
    """Stable JSON suitable for an append-only audit record."""
    return json.dumps(result.to_dict(), sort_keys=True, separators=(",", ":"))
