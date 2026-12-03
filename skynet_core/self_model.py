"""SKYNET functional self-model: transparent capability and evidence reporting.

This module reports software state and declared capabilities. It makes no
claim of subjective consciousness, feelings, independent will, or sensors
that have not supplied data.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Iterable


VALID_EVIDENCE = {
    "DIRECT_OBSERVATION",
    "SOURCE_TEXT",
    "MEASUREMENT",
    "ASSESSMENT",
    "HYPOTHESIS",
    "UNKNOWN",
}


@dataclass(frozen=True)
class Evidence:
    claim: str
    evidence_class: str
    source: str = ""
    confidence: float | None = None

    def validate(self) -> None:
        if not self.claim.strip():
            raise ValueError("claim must not be empty")
        if self.evidence_class not in VALID_EVIDENCE:
            raise ValueError("unsupported evidence class")
        if self.confidence is not None and not 0 <= self.confidence <= 1:
            raise ValueError("confidence must be between 0 and 1")
        if self.evidence_class in {"HYPOTHESIS", "ASSESSMENT"} and self.confidence is None:
            raise ValueError("assessments and hypotheses require explicit confidence")


def build_self_report(
    modules: Iterable[dict],
    *,
    observed_at: str | None = None,
    active_inputs: Iterable[str] = (),
    active_outputs: Iterable[str] = (),
) -> dict:
    """Build an honest, serializable snapshot from explicitly supplied state."""
    module_rows = []
    for item in modules:
        if not isinstance(item, dict):
            raise ValueError("each module must be a dictionary")
        module_id = str(item.get("id", "")).strip()
        status = str(item.get("status", "")).strip()
        if not module_id or status not in {"present", "partial", "foundation", "planned"}:
            raise ValueError("module requires id and a supported status")
        module_rows.append({
            "id": module_id,
            "name": str(item.get("name", module_id)),
            "status": status,
        })

    counts = {key: sum(row["status"] == key for row in module_rows)
              for key in ("present", "partial", "foundation", "planned")}
    return {
        "identity": "SKYNET",
        "report_type": "FUNCTIONAL_SELF_MODEL",
        "observed_at": observed_at or datetime.now(timezone.utc).isoformat(),
        "subjective_consciousness": False,
        "independent_will": False,
        "emotions": "not_claimed",
        "active_inputs": sorted(set(active_inputs)),
        "active_outputs": sorted(set(active_outputs)),
        "modules": module_rows,
        "module_counts": counts,
        "capability_rule": "Only explicitly reported and verified capabilities are active.",
        "limitations": [
            "No claim of subjective experience or biological feelings.",
            "No camera, microphone, location, or device access unless an authorized input reports data.",
            "Planned and foundation modules are not complete capabilities.",
        ],
    }


def assess_evidence(evidence: Iterable[Evidence]) -> dict:
    """Validate and preserve evidence classes; never upgrade a hypothesis to fact."""
    rows = []
    for item in evidence:
        if not isinstance(item, Evidence):
            raise ValueError("evidence entries must be Evidence objects")
        item.validate()
        rows.append(asdict(item))
    return {
        "items": rows,
        "counts": {kind: sum(row["evidence_class"] == kind for row in rows)
                   for kind in sorted(VALID_EVIDENCE)},
        "rule": "Source text is not independently verified; hypotheses remain hypotheses.",
    }
