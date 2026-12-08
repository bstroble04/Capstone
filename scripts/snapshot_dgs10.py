"""Retrieve and persist actual ALFRED DGS10 evidence for a decision date."""
from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.integration.dgs10_evidence import retrieve_and_snapshot


if __name__ == "__main__":
    evidence = retrieve_and_snapshot(date(2026, 10, 16), 5.00, ROOT / "data" / "dgs10_snapshots")
    print(evidence.to_dict())
