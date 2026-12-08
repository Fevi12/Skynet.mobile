# SKYNET Evolution Lab — first executable foundation

The initial Evolution Lab is a **proposal evaluator**, not an autonomous code
writer or deployment agent. It is intentionally standard-library-only.

## What it does

- Compares baseline and candidate scores on separate holdout outcomes.
- Requires a minimum sample count and a scoped feedback signal.
- Rejects changes to protected security, permissions, secrets, approvals,
  release-signing and key-material paths.
- Produces a deterministic JSON audit record.
- Returns `ready_for_review` at most; it never deploys a candidate.

## Run tests

From the repository root:

```sh
python -m unittest discover -s tests -p 'test_evolution_lab.py' -v
```

## Minimal example

```python
from skynet_core.evolution_lab import LearningProposal, Outcome, evaluate

proposal = LearningProposal(
    proposal_id="retrieval-001",
    summary="Evaluate a reviewed ranking adjustment",
    target="retrieval.ranking",
    changed_paths=("skynet_core/retrieval/ranker.py",),
    baseline=tuple(Outcome(.70, str(i)) for i in range(6)),
    candidate=tuple(Outcome(.76, str(i)) for i in range(6)),
    feedback_count=2,
)
print(evaluate(proposal).to_dict())
```

## Deliberate limitations

Scores must be measured by a caller; this module does not claim semantic
understanding or model training. It does not run generated code, edit files,
change policy, access credentials, or publish releases. A human reviewer and
the repository's normal CI remain mandatory.
