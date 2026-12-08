"""Finalize the approved limited evidence-review artifact without making an API request."""
import hashlib
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.ai.human_correction import APPROVED_LIMITED
from src.ai.output_guard import validate_committee_review

APPROVAL_STATEMENT = "I have reviewed the proposed corrected AI response and approve it for use as a limited evidence review, subject to the two minor improvements identified. I understand this does not authorize financial implementation."


if __name__ == "__main__":
    proposed_path = ROOT / "outputs" / "ai_review" / "proposed_correction_20261208T185151Z.json"
    proposed_bytes = proposed_path.read_bytes()
    proposed = json.loads(proposed_bytes)
    corrected = json.loads(proposed["human_corrected_response"])
    corrected["evidence_assessment"].append({"classification": "verified_fact", "text": "The endowment governance result requires committee review.", "evidence_ids": ["E3"]})
    live_path = ROOT / "outputs" / "ai_review" / "final_review_20261208T162747Z.json"
    live_bytes = live_path.read_bytes()
    finalized_raw = json.dumps(corrected, indent=2, sort_keys=True)
    guard = validate_committee_review(finalized_raw, proposed["evidence_packet"])
    finalization_changes = [
        {"field": "evidence_assessment", "original_text": "No explicit E3 governance-result item.", "corrected_text": "The endowment governance result requires committee review.", "reason": "Retain the existing deterministic governance result in the approved limited evidence review.", "evidence_ids": ["E3"]},
        {"field": "source_artifact", "original_text": proposed["source_artifact"], "corrected_text": "outputs/ai_review/final_review_20261208T162747Z.json", "reason": "Use repository-relative lineage so a fresh clone can verify the source hash.", "evidence_ids": ["E1"]},
    ]
    now = datetime.now(timezone.utc)
    record = {
        "record_type": "finalized_corrected_ai_review_not_live_api",
        "saved_at_utc": now.isoformat(),
        "approval_date": date.today().isoformat(),
        "student_approval_status": APPROVED_LIMITED,
        "student_approval_statement": APPROVAL_STATEMENT,
        "approval_scope": "Approved for limited AI evidence-review use only; does not accept original live responses, authorize financial implementation, approve the entire system, or state a final financial recommendation.",
        "source_proposed_correction": str(proposed_path.relative_to(ROOT)).replace("\\", "/"),
        "source_proposed_correction_sha256": hashlib.sha256(proposed_bytes).hexdigest(),
        "source_artifact": str(live_path.relative_to(ROOT)).replace("\\", "/"),
        "source_artifact_sha256": hashlib.sha256(live_bytes).hexdigest(),
        "original_raw_ai_response": proposed["original_raw_ai_response"],
        "evidence_packet": proposed["evidence_packet"],
        "finalized_corrected_response": finalized_raw,
        "change_log": proposed["change_log"],
        "finalization_change_log": finalization_changes,
        "assistance_disclosure": "ChatGPT reviewed the actual AI artifact, identified potential issues, provided brainstorming assistance, and corrected grammar. The student wrote the final human-review responses and selected the approval scope. Codex prepared this finalized corrected artifact from the pending proposed correction.",
        "guard": guard,
        "ai_evidence_review_complete": guard["accepted"],
        "committee_packet_complete": False,
        "committee_packet_completion_reason": "Other deterministic financial, governance, and human decision requirements remain incomplete; the endowment authorization remains DO NOT AUTHORIZE REBALANCE.",
        "live_api_request_made": False,
    }
    output = ROOT / "outputs" / "ai_review" / f"finalized_correction_{now.strftime('%Y%m%dT%H%M%SZ')}.json"
    output.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"RECORD={output}")
    print(f"GUARD_ACCEPTED={guard['accepted']}")
    print(f"AI_EVIDENCE_REVIEW_COMPLETE={record['ai_evidence_review_complete']}")
    print(f"COMMITTEE_PACKET_COMPLETE={record['committee_packet_complete']}")
