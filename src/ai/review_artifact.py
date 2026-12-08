"""Safe loading of saved AI-review artifacts for the Streamlit evidence-review tab."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


CORRECTION_RECORD_TYPES = {"proposed_corrected_ai_review_not_live_api", "finalized_corrected_ai_review_not_live_api"}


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
    actual = hashlib.sha256(candidate.read_bytes()).hexdigest()
    return {"verified": actual == expected, "source_artifact": source, "expected_sha256": expected, "actual_sha256": actual}
