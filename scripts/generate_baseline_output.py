"""Write the committed deterministic baseline output; no network call occurs."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.integration.baseline import run_committed_baseline


if __name__ == "__main__":
    output = ROOT / "outputs" / "phase2_baseline.json"
    output.write_text(json.dumps(run_committed_baseline(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(output)
