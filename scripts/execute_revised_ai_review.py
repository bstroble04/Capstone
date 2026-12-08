"""Execute one authorized Phase 3D AI review and preserve its complete record."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.ai.committee_review import api_configuration_status, build_evidence_packet, generate_committee_review
from src.ai.output_guard import validate_committee_review


def parse_response(raw_response: str | None) -> dict | list | None:
    """Preserve raw text regardless of whether the provider returned valid JSON."""
    if not raw_response:
        return None
    try:
        return json.loads(raw_response)
    except json.JSONDecodeError:
        return None


if __name__ == "__main__":
    config = api_configuration_status()
    packet = build_evidence_packet()
    response = generate_committee_review(packet)  # Exactly one authorized live request.
    raw_response = response.get("raw_response")
    guard = validate_committee_review(raw_response, packet) if raw_response else {
        "accepted": False,
        "errors": [response.get("error", "No AI response available.")],
        "review": None,
    }
    now = datetime.now(timezone.utc)
    record = {
        "record_type": "actual_phase3d_revised_ai_review",
        "saved_at_utc": now.isoformat(),
        "financial_decision_date": packet["evidence"]["E1"]["value"],
        "backend": config["backend"],
        "model_requested": config["model"],
        "api_response": response,
        "evidence_packet": packet,
        "parsed_structured_response": parse_response(raw_response),
        "guard": guard,
        "guard_warnings": [],
        "human_review_status": "PENDING — no human acceptance, modification, or rejection recorded",
        "live_request_count": 1,
    }
    folder = ROOT / "outputs" / "ai_review"
    folder.mkdir(parents=True, exist_ok=True)
    output = folder / f"revised_review_{now.strftime('%Y%m%dT%H%M%SZ')}.json"
    output.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"RECORD={output}")
    print(f"SOURCE={response.get('source')}")
    print(f"MODEL={response.get('model')}")
    print(f"BACKEND={config['backend']}")
    print(f"INTERACTION_DATE_UTC={response.get('interaction_date_utc')}")
    print(f"GUARD_ACCEPTED={guard['accepted']}")
    print(f"GUARD_ERROR_COUNT={len(guard['errors'])}")
