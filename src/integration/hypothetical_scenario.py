"""Controlled hypothetical DGS10 sensitivity using the committed integrated engines."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from src.integration.adm_rate_adapter import run_adm_with_hypothetical_dgs10
from src.integration.baseline import run_committed_baseline
from src.investment.project2_engine import run_project2_analysis


def run_hypothetical_dgs10_scenario(scenario_rate_percent: float) -> dict[str, Any]:
    """Execute a scenario without replacing verified evidence or real authorization."""
    baseline = run_committed_baseline()
    evidence = baseline["evidence"]
    threshold = evidence["governance_threshold_percent"]
    if not 0.0 <= scenario_rate_percent < 100.0:
        raise ValueError("Hypothetical DGS10 percentage must be between zero and one hundred.")
    from src.integration.baseline import load_committed_evidence
    scenario_adm = run_adm_with_hypothetical_dgs10(load_committed_evidence(), scenario_rate_percent)
    endowment_analysis = run_project2_analysis(Path(__file__).parents[2] / "data" / "source_project2" / "prices.csv", annual_cost_bps=baseline["endowment"]["implementation_cost_bps"])
    selected = endowment_analysis["constrained"]
    hypothetical_governance = "COMMITTEE REVIEW REQUIRED" if scenario_rate_percent >= threshold else "ELIGIBLE FOR COMMITTEE REVIEW"
    return {
        "record_type": "hypothetical_dgs10_sensitivity",
        "scenario_assumptions": {
            "input": "DGS10",
            "scenario_rate_percent": scenario_rate_percent,
            "baseline_rate_percent": evidence["value_percent"],
            "all_other_financial_assumptions": "Held constant from committed baseline.",
            "evidence_limitation": "Hypothetical sensitivity only; not a verified historical ALFRED observation. Baseline observation date, vintage date, and snapshot remain unchanged.",
        },
        "verified_baseline": baseline,
        "hypothetical_adm": scenario_adm,
        "hypothetical_endowment_metrics": {
            "weights": dict(zip(endowment_analysis["inputs"]["tickers"], selected["weights"])),
            "expected_return_gross": selected["expected_return"],
            "expected_return_net": selected["net_expected_return"],
            "annualized_volatility": selected["volatility"],
            "mandate_checks": selected["checks"],
        },
        "hypothetical_governance_decision": hypothetical_governance,
        "hypothetical_implementation_state": "HYPOTHETICAL - NOT AN ACTUAL AUTHORIZATION",
        "actual_financial_implementation_decision": baseline["deterministic_decision_gates"]["endowment"],
    }
