"""Safe loading of saved AI-review artifacts for the Streamlit evidence-review tab."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


CORRECTION_RECORD_TYPES = {"proposed_corrected_ai_review_not_live_api", "finalized_corrected_ai_review_not_live_api"}
FINALIZED_CORRECTION_TYPE = "finalized_corrected_ai_review_not_live_api"
LIMITED_APPROVAL = "APPROVED_FOR_LIMITED_EVIDENCE_REVIEW"


def load_review_artifact(path: Path) -> dict[str, Any]:
    """Load a saved review without executing an API request or trusting its guard result."""
    record = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(record, dict):
        raise ValueError("Saved AI review artifact must be a JSON object.")
    packet = record.get("evidence_packet")
    if not isinstance(packet, dict):
        raise ValueError("Saved AI review artifact is missing its evidence packet.")
    if record.get("record_type") in CORRECTION_RECORD_TYPES:
        response_key = "finalized_corrected_response" if record.get("record_type") == "finalized_corrected_ai_review_not_live_api" else "human_corrected_response"
        if not isinstance(record.get(response_key), str) or not isinstance(record.get("change_log"), list):
            raise ValueError("Proposed correction artifact is missing corrected response or change history.")
    elif not isinstance(record.get("api_response"), dict):
        raise ValueError("Saved AI review artifact is missing its API response.")
    if not isinstance(packet.get("evidence"), dict):
        raise ValueError("Saved AI review artifact has an invalid evidence packet.")
    return record


def verify_source_artifact(root: Path, record: dict[str, Any]) -> dict[str, Any]:
    """Verify a repository-relative source artifact and its recorded SHA-256."""
    import hashlib

    source = record.get("source_artifact")
    expected = record.get("source_artifact_sha256")
    if not isinstance(source, str) or not isinstance(expected, str) or Path(source).is_absolute():
        return {"verified": False, "reason": "Source artifact path must be repository-relative with a recorded hash."}
    candidate = (root / source).resolve()
    if root.resolve() not in candidate.parents or not candidate.is_file():
        return {"verified": False, "reason": "Source artifact is missing or outside the repository."}
    content = candidate.read_bytes()
    actual = hashlib.sha256(content).hexdigest()
    # Git checkout line-ending conversion must not invalidate an otherwise
    # byte-identical JSON artifact in a fresh clone. Only newline normalization
    # is allowed as a fallback; all other content still changes the hash.
    normalized_lf = content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    normalized_crlf = normalized_lf.replace(b"\n", b"\r\n")
    normalized_hashes = {
        "normalized_lf": hashlib.sha256(normalized_lf).hexdigest(),
        "normalized_crlf": hashlib.sha256(normalized_crlf).hexdigest(),
    }
    verification_mode = "exact" if actual == expected else next((mode for mode, digest in normalized_hashes.items() if digest == expected), None)
    return {"verified": verification_mode is not None, "verification_mode": verification_mode, "source_artifact": source, "expected_sha256": expected, "actual_sha256": actual}


def load_approved_review_for_baseline(root: Path, baseline: dict[str, Any]) -> dict[str, Any] | None:
    """Load only a baseline-matching, human-approved correction without an API call."""
    folder = root / "outputs" / "ai_review"
    if not folder.is_dir():
        return None
    for path in sorted(folder.glob("*.json"), reverse=True):
        try:
            record = load_review_artifact(path)
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        evaluation = evaluate_saved_review_for_baseline(root, record, baseline)
        if evaluation["active_readiness"]:
            return {"path": path, "record": record, "guard": evaluation["guard"], "lineage": evaluation["lineage"]}
    return None


def evaluate_saved_review_for_baseline(root: Path, record: dict[str, Any], baseline: dict[str, Any]) -> dict[str, Any]:
    """Revalidate a selected artifact and decide whether it can establish readiness.

    All saved artifacts remain inspectable.  Only a finalized, limited-approved
    correction that matches the active deterministic packet, has verified source
    lineage, and passes the guard again can establish active AI-review readiness.
    """
    from src.ai.committee_review import build_evidence_packet
    from src.ai.output_guard import validate_committee_review

    packet = record["evidence_packet"]
    is_correction = record.get("record_type") in CORRECTION_RECORD_TYPES
    response_key = "finalized_corrected_response" if record.get("record_type") == FINALIZED_CORRECTION_TYPE else "human_corrected_response"
    raw_response = record.get(response_key, "") if is_correction else record.get("api_response", {}).get("raw_response", "")
    guard = validate_committee_review(raw_response, packet) if raw_response else {"accepted": False, "errors": ["No AI response available."], "review": None}
    lineage = verify_source_artifact(root, record) if is_correction else {"verified": False, "reason": "Live-response artifacts cannot establish corrected-review approval."}
    expected_packet = build_evidence_packet(baseline)
    baseline_matches = json.dumps(packet, sort_keys=True) == json.dumps(expected_packet, sort_keys=True)
    limited_approval = record.get("student_approval_status") == LIMITED_APPROVAL
    active = bool(
        record.get("record_type") == FINALIZED_CORRECTION_TYPE
        and limited_approval
        and baseline_matches
        and lineage.get("verified")
        and guard.get("accepted")
    )
    reasons = []
    if record.get("record_type") != FINALIZED_CORRECTION_TYPE:
        reasons.append("artifact is not a finalized corrected review")
    if not limited_approval:
        reasons.append("student approval is not limited approved")
    if not baseline_matches:
        reasons.append("artifact evidence does not match the active baseline")
    if not lineage.get("verified"):
        reasons.append(lineage.get("reason", "source lineage did not verify"))
    if not guard.get("accepted"):
        reasons.append("fresh output-guard validation failed")
    return {
        "active_readiness": active,
        "guard": guard,
        "lineage": lineage,
        "baseline_matches": baseline_matches,
        "reason": "; ".join(reasons) if reasons else "finalized approved correction matches the active baseline",
    }
