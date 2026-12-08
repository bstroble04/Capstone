"""Create a separately labeled, student-status-gated human correction artifact; no API call."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.ai.human_correction import PENDING, VALID_STATUSES, build_human_correction_artifact


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, help="Saved live-response artifact to preserve unchanged.")
    parser.add_argument("--corrected-json", required=True, help="Student-edited JSON review file.")
    parser.add_argument("--changes-json", required=True, help="JSON array documenting each edit and reason.")
    parser.add_argument("--assistance-disclosure", required=True, help="Accurate disclosure for the proposed correction.")
    parser.add_argument("--student-approval-status", choices=sorted(VALID_STATUSES), default=PENDING)
    args = parser.parse_args()
    source = (ROOT / args.source).resolve() if not Path(args.source).is_absolute() else Path(args.source)
    corrected = Path(args.corrected_json).read_text(encoding="utf-8")
    changes = json.loads(Path(args.changes_json).read_text(encoding="utf-8"))
    record = build_human_correction_artifact(source, corrected, changes, args.assistance_disclosure, args.student_approval_status)
    output = ROOT / "outputs" / "ai_review" / f"human_correction_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    output.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"RECORD={output}")
    print(f"GUARD_ACCEPTED={record['guard']['accepted']}")
    print(f"COMMITTEE_PACKET_COMPLETE={record['committee_packet_complete']}")
