"""Execute the locked hypothetical DGS10 sensitivity; no network or AI request occurs."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.integration.hypothetical_scenario import run_hypothetical_dgs10_scenario


def differences(baseline: dict, scenario: dict) -> dict:
    return {
        "dgs10_percent": scenario["scenario_assumptions"]["scenario_rate_percent"] - baseline["evidence"]["value_percent"],
        "adm_risk_free_rate": scenario["hypothetical_adm"]["capm"]["risk_free_rate_decimal"] - baseline["adm_integrated_capstone"]["risk_free_rate"],
        "adm_cost_of_equity": scenario["hypothetical_adm"]["capm"]["cost_of_equity"] - baseline["adm_integrated_capstone"]["cost_of_equity"],
        "adm_wacc": scenario["hypothetical_adm"]["wacc"] - baseline["adm_integrated_capstone"]["wacc"],
        "adm_enterprise_value": scenario["hypothetical_adm"]["dcf"]["enterprise_value"] - baseline["adm_integrated_capstone"]["enterprise_value"],
        "adm_residual_equity_value_per_share": scenario["hypothetical_adm"]["dcf"]["per_share"] - baseline["adm_integrated_capstone"]["equity_value_per_share"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prediction-commit", required=True)
    parser.add_argument("--scenario-rate", type=float, default=4.75)
    args = parser.parse_args()
    scenario = run_hypothetical_dgs10_scenario(args.scenario_rate)
    baseline = scenario["verified_baseline"]
    now = datetime.now(timezone.utc)
    record = {
        "record_type": "executed_locked_changed_input_hypothetical_scenario",
        "executed_at_utc": now.isoformat(),
        "prediction_commit": args.prediction_commit,
        "financial_decision_date": baseline["evidence"]["decision_date"],
        "scenario": scenario,
        "actual_changes_from_verified_baseline": differences(baseline, scenario),
        "execution_limitations": "Hypothetical sensitivity; no historical ALFRED observation was created or replaced, no live AI request was made, and no financial implementation is authorized.",
    }
    output = ROOT / "outputs" / f"locked_changed_input_dgs10_{now.strftime('%Y%m%dT%H%M%SZ')}.json"
    output.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"RECORD={output}")
    print(f"EXECUTED_AT_UTC={now.isoformat()}")
    print(f"HYPOTHETICAL_GOVERNANCE={scenario['hypothetical_governance_decision']}")
    print(f"ACTUAL_IMPLEMENTATION={scenario['actual_financial_implementation_decision']}")
