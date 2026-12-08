"""Deterministic integration of reused endowment and ADM components."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from src.integration.adm_rate_adapter import RateEvidenceError, run_adm_with_dgs10
from src.integration.dgs10_evidence import DGS10Evidence
from src.investment.project2_engine import run_project2_analysis


def integrate(evidence: DGS10Evidence, price_file: str | Path, *, annual_cost_bps: float = 10.0) -> dict[str, Any]:
    """Return distinct component evidence joined only by the shared DGS10 record."""
    endowment = run_project2_analysis(price_file, annual_cost_bps=annual_cost_bps)
    endowment_authorization = "DO NOT AUTHORIZE REBALANCE" if evidence.governance_decision != "ELIGIBLE FOR COMMITTEE REVIEW" else "ELIGIBLE FOR COMMITTEE REVIEW ONLY"
    try:
        corporate: dict[str, Any] = run_adm_with_dgs10(evidence)
    except RateEvidenceError as error:
        corporate = {"authorization": "WITHHELD", "reason": str(error)}
    return {
        "shared_dgs10_evidence": evidence.to_dict(),
        "corporate_component": corporate,
        "endowment_component": {"authorization": endowment_authorization, "analysis": endowment},
        "integration_boundary": "ADM valuation is corporate-specific and does not alter ETF weights or represent the ETF portfolio.",
    }
