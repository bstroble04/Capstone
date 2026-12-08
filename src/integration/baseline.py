"""Load and execute the committed deterministic Phase 2 baseline."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.corporate import adm_integrated_model as adm
from src.integration.adm_rate_adapter import run_adm_with_dgs10
from src.integration.dgs10_evidence import DGS10Evidence
from src.integration.integration_engine import integrate
from src.investment.project2_engine import run_project2_analysis


ROOT = Path(__file__).parents[2]
SNAPSHOT = ROOT / "data" / "dgs10_snapshots" / "dgs10_2026-10-16_evidence.json"
PRICE_FILE = ROOT / "data" / "source_project2" / "prices.csv"


def load_committed_evidence(path: Path = SNAPSHOT) -> DGS10Evidence:
    """Load a committed actual-evidence snapshot without contacting an API."""
    return DGS10Evidence(**json.loads(path.read_text(encoding="utf-8")))


def mandate_statuses(portfolio: dict[str, Any]) -> dict[str, str]:
    return {item["Rule"]: item["Status"] for item in portfolio["checks"]}


def run_committed_baseline() -> dict[str, Any]:
    """Calculate baseline results using only committed data and copied engines."""
    evidence = load_committed_evidence()
    original_model = adm.run_model()
    original_dcf = adm.dcf(original_model)
    integrated = run_adm_with_dgs10(evidence)
    endowment = run_project2_analysis(PRICE_FILE, annual_cost_bps=10.0)
    selected = endowment["constrained"]
    if selected is None:
        raise RuntimeError("The committed 10-bps baseline must produce a constrained portfolio.")
    combined = integrate(evidence, PRICE_FILE, annual_cost_bps=10.0)
    return {
        "run_type": "committed_deterministic_baseline",
        "evidence": evidence.to_dict(),
        "adm_original_project_inputs": {
            "risk_free_rate": adm.INPUTS["risk_free_rate"],
            "cost_of_equity": adm.INPUTS["cost_of_equity"],
            "wacc": original_dcf["wacc"],
            "enterprise_value": original_dcf["enterprise_value"],
            "equity_value_per_share": original_dcf["per_share"],
        },
        "adm_integrated_capstone": {
            "risk_free_rate": integrated["capm"]["risk_free_rate_decimal"],
            "cost_of_equity": integrated["capm"]["cost_of_equity"],
            "wacc": integrated["wacc"],
            "enterprise_value": integrated["dcf"]["enterprise_value"],
            "equity_value_per_share": integrated["dcf"]["per_share"],
            "financial_statement_validation": integrated["financial_statement_validation"],
            "facility_failures": integrated["dcf"].get("facility_failures", {}),
            "preserved_original_inputs": integrated["preserved_original_inputs"],
        },
        "endowment": {
            "implementation_cost_bps": 10.0,
            "weights": dict(zip(endowment["inputs"]["tickers"], selected["weights"])),
            "expected_return_gross": selected["expected_return"],
            "expected_return_net": selected["net_expected_return"],
            "annualized_volatility": selected["volatility"],
            "reserve_weight": selected["reserve_weight"],
            "mandate_checks": selected["checks"],
        },
        "deterministic_decision_gates": {
            "corporate": combined["corporate_component"]["authorization"],
            "endowment": combined["endowment_component"]["authorization"],
            "boundary": combined["integration_boundary"],
        },
    }
