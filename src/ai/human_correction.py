"""Explicit, non-live artifacts for student-reviewed corrections to an AI response."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.ai.output_guard import committee_packet_complete, validate_committee_review

PENDING = "PENDING_STUDENT_APPROVAL"
APPROVED = "APPROVED_BY_STUDENT"
APPROVED_LIMITED = "APPROVED_FOR_LIMITED_EVIDENCE_REVIEW"
REJECTED = "REJECTED_BY_STUDENT"
VALID_STATUSES = {PENDING, APPROVED, APPROVED_LIMITED, REJECTED}


def build_human_correction_artifact(
    source_path: Path,
    corrected_response: str | dict[str, Any],
    change_log: list[dict[str, Any]],
    assistance_disclosure: str,
    student_approval_status: str = PENDING,
) -> dict[str, Any]:
    """Create a transparent correction record; it is never represented as live AI output."""
    if student_approval_status not in VALID_STATUSES:
        raise ValueError("student_approval_status must record pending, approved, or rejected student action.")
    expected_change_keys = {"field", "original_text", "corrected_text", "reason", "evidence_ids"}
    if not isinstance(assistance_disclosure, str) or not assistance_disclosure.strip():
        raise ValueError("assistance_disclosure must accurately describe correction assistance.")
    if not change_log or any(
        set(change) != expected_change_keys
        or not all(isinstance(change[key], str) and change[key].strip() for key in ("field", "original_text", "corrected_text", "reason"))
        or not isinstance(change["evidence_ids"], list)
        or not change["evidence_ids"]
        or not all(isinstance(identifier, str) and identifier.strip() for identifier in change["evidence_ids"])
        for change in change_log
    ):
        raise ValueError("change_log must contain nonempty field, original_text, corrected_text, reason, and evidence_ids entries.")
    source_bytes = source_path.read_bytes()
    source = json.loads(source_bytes)
    original_response = source.get("api_response", {}).get("raw_response")
    packet = source.get("evidence_packet")
    if not isinstance(original_response, str) or not isinstance(packet, dict):
        raise ValueError("Source artifact must preserve raw AI response and evidence packet.")
    corrected_raw = corrected_response if isinstance(corrected_response, str) else json.dumps(corrected_response, indent=2, sort_keys=True)
    guard = validate_committee_review(corrected_raw, packet)
    return {
        "record_type": "proposed_corrected_ai_review_not_live_api",
        "saved_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_artifact": str(source_path),
        "source_artifact_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "original_raw_ai_response": original_response,
        "human_corrected_response": corrected_raw,
        "evidence_packet": packet,
        "change_log": change_log,
        "assistance_disclosure": assistance_disclosure,
        "student_approval_status": student_approval_status,
        "guard": guard,
        "committee_packet_complete": student_approval_status == APPROVED and committee_packet_complete(guard),
    }
