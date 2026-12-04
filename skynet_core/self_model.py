"""SKYNET functional self-model: transparent capability and evidence reporting.

This module reports software state and declared capabilities. It makes no
claim of subjective consciousness, feelings, independent will, or sensors
that have not supplied data.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import math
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
        if not isinstance(self.claim, str) or not self.claim.strip():
            raise ValueError("claim must be non-empty text")
        if not isinstance(self.evidence_class, str) or self.evidence_class not in VALID_EVIDENCE:
            raise ValueError("unsupported evidence class")
        if not isinstance(self.source, str) or len(self.source) > 512:
            raise ValueError("source must be text no longer than 512 characters")
        if self.confidence is not None:
            if (isinstance(self.confidence, bool)
                    or not isinstance(self.confidence, (int, float))
                    or not math.isfinite(self.confidence)
                    or not 0 <= self.confidence <= 1):
                raise ValueError("confidence must be a finite number between 0 and 1")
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
    seen_ids: set[str] = set()
    for item in modules:
        if not isinstance(item, dict):
            raise ValueError("each module must be a dictionary")
        module_id = item.get("id")
        status = item.get("status")
        name = item.get("name", module_id)
        if (not isinstance(module_id, str) or not module_id.strip()
                or len(module_id) > 128
                or not isinstance(status, str)
                or status not in {"present", "partial", "foundation", "planned"}
                or not isinstance(name, str) or not name.strip() or len(name) > 120):
            raise ValueError("module requires a bounded id, name and supported status")
        module_id = module_id.strip()
        if module_id in seen_ids:
            raise ValueError("module ids must be unique")
        seen_ids.add(module_id)
        module_rows.append({"id": module_id, "name": name.strip(), "status": status})

    timestamp = observed_at or datetime.now(timezone.utc).isoformat()
    if not isinstance(timestamp, str) or len(timestamp) > 40:
        raise ValueError("observed_at must be a bounded timezone-aware ISO date/time")
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("observed_at must be a valid timezone-aware ISO date/time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("observed_at must include a timezone")
    timestamp = parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

    def clean_labels(values: Iterable[str], field: str) -> list[str]:
        try:
            labels = list(values)
        except TypeError as exc:
            raise ValueError(f"{field} must be an iterable of labels") from exc
        if any(not isinstance(value, str) or not value.strip() or len(value) > 80 for value in labels):
            raise ValueError(f"{field} entries must be non-empty text up to 80 characters")
        return sorted({value.strip() for value in labels})

    counts = {key: sum(row["status"] == key for row in module_rows)
              for key in ("present", "partial", "foundation", "planned")}
    return {
        "identity": "SKYNET",
        "report_type": "FUNCTIONAL_SELF_MODEL",
        "observed_at": timestamp,
        "subjective_consciousness": False,
        "independent_will": False,
        "emotions": "not_claimed",
        "active_inputs": clean_labels(active_inputs, "active_inputs"),
        "active_outputs": clean_labels(active_outputs, "active_outputs"),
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
