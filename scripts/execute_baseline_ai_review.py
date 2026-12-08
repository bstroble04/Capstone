"""Execute exactly one user-authorized baseline RCAC evidence review."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.ai.committee_review import build_evidence_packet, generate_committee_review
from src.ai.output_guard import validate_committee_review


if __name__ == "__main__":
    packet = build_evidence_packet()
    response = generate_committee_review(packet)  # One and only one request in this script invocation.
    guard = validate_committee_review(response["raw_response"], packet) if response.get("raw_response") else {"accepted": False, "errors": [response.get("error", "No AI response.")], "review": None}
    record = {"record_type": "actual_baseline_ai_review", "saved_at_utc": datetime.now(timezone.utc).isoformat(), "financial_decision_date": packet["evidence"]["E1"]["value"], "evidence_packet": packet, "api_response": response, "guard": guard, "human_review_status": "PENDING — no human acceptance, modification, or rejection recorded"}
    folder = ROOT / "outputs" / "ai_review"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"baseline_review_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"RECORD={path}")
    print(f"SOURCE={response.get('source')}")
    print(f"MODEL={response.get('model')}")
    print(f"GUARD_ACCEPTED={guard['accepted']}")
    print(f"GUARD_ERROR_COUNT={len(guard['errors'])}")
