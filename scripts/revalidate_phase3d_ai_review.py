"""Revalidate the preserved Phase 3D raw response without a new AI request."""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.ai.output_guard import committee_packet_complete, validate_committee_review


if __name__ == "__main__":
    source_path = ROOT / "outputs" / "ai_review" / "revised_review_20261208T161215Z.json"
    source_bytes = source_path.read_bytes()
    source = json.loads(source_bytes)
    guard = validate_committee_review(source["api_response"]["raw_response"], source["evidence_packet"])
    record = {
        "record_type": "phase3e_revalidation_of_preserved_phase3d_response",
        "saved_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_artifact": str(source_path.relative_to(ROOT)).replace("\\", "/"),
        "source_artifact_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "live_ai_request_made": False,
        "revised_guard": guard,
        "committee_packet_complete": committee_packet_complete(guard),
        "human_review_status": "PENDING — no human acceptance, modification, or rejection recorded",
    }
    output = ROOT / "outputs" / "ai_review" / "revised_review_20261208T161215Z_phase3e_revalidation.json"
    output.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"RECORD={output}")
    print(f"GUARD_ACCEPTED={guard['accepted']}")
    print(f"GUARD_ERROR_COUNT={len(guard['errors'])}")
