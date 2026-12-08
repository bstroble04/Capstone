"""Revalidate the preserved Phase 3B response without making an AI request."""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.ai.committee_review import build_evidence_packet
from src.ai.output_guard import committee_packet_complete, validate_committee_review


if __name__ == "__main__":
    original_path = ROOT / "outputs" / "ai_review" / "baseline_review_20261203T154913Z.json"
    original_bytes = original_path.read_bytes()
    original = json.loads(original_bytes)
    packet = build_evidence_packet()
    guard = validate_committee_review(original["api_response"]["raw_response"], packet)
    record = {
        "record_type": "phase3c_revalidation_of_preserved_actual_response",
        "saved_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_artifact": str(original_path.relative_to(ROOT)).replace("\\", "/"),
        "source_artifact_sha256": hashlib.sha256(original_bytes).hexdigest(),
        "live_ai_request_made": False,
        "original_interaction_date_utc": original["api_response"]["interaction_date_utc"],
        "original_model": original["api_response"]["model"],
        "revised_evidence_packet": packet,
        "revised_guard": guard,
        "committee_packet_complete": committee_packet_complete(guard),
        "human_decision_note": "The student recorded MODIFY only for the governance-threshold claim; this is not approval of the original response.",
    }
    folder = ROOT / "outputs" / "ai_review"
    output = folder / "baseline_review_20261203T154913Z_phase3c_revalidation.json"
    output.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"RECORD={output}")
    print(f"GUARD_ACCEPTED={guard['accepted']}")
    print(f"GUARD_ERROR_COUNT={len(guard['errors'])}")
