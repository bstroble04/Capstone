"""CAPM adapter that applies verified Project 2 DGS10 evidence to Project 1."""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from src.corporate import adm_integrated_model as adm
from src.corporate.adm_valuation_model import validation_results
from src.integration.dgs10_evidence import DGS10Evidence


class RateEvidenceError(ValueError):
    """Raised when a rate-dependent ADM valuation would rely on unsupported evidence."""


def _run_adm_with_rate_percent(rate_percent: float, *, rate_source: str, limitation: str) -> dict[str, Any]:
    """Run the copied ADM model for a validated rate input without mutating Project 1."""
    rate_decimal = rate_percent / 100.0
    if not 0.0 <= rate_decimal < 1.0:
        raise RateEvidenceError("ADM rate-dependent valuation withheld: DGS10 percentage is outside valid bounds.")
    inputs = deepcopy(adm.INPUTS)
    original = deepcopy(inputs)
    inputs["risk_free_rate"] = rate_decimal
    inputs["cost_of_equity"] = rate_decimal + inputs["beta"] * inputs["equity_risk_premium"]
    model = adm.run_model(inputs)
    valuation = adm.dcf(model)
    return {
        "authorization": "RATE-DEPENDENT VALUATION AVAILABLE",
        "rate_source": rate_source,
        "capm": {"risk_free_rate_decimal": rate_decimal, "beta": inputs["beta"], "equity_risk_premium": inputs["equity_risk_premium"], "cost_of_equity": inputs["cost_of_equity"]},
        "wacc": valuation["wacc"], "dcf": valuation,
        "financial_statement_validation": validation_results(model),
        "preserved_original_inputs": {key: original[key] for key in ("beta", "equity_risk_premium", "cost_of_debt", "market_capitalization", "terminal_growth", "tax_rate", "revenue_growth", "gross_margin", "capex")},
        "limitation": limitation,
    }


def run_adm_with_dgs10(evidence: DGS10Evidence) -> dict[str, Any]:
    """Run the original ADM engine using verified DGS10 as the CAPM rate proxy.

    Only risk-free rate and its dependent CAPM cost of equity change. Beta, ERP,
    debt cost, market capitalization, operating assumptions, and terminal growth
    remain the copied Project 1 assumptions.
    """
    if not evidence.is_verified or evidence.units != "percent per annum":
        raise RateEvidenceError("ADM rate-dependent valuation withheld: DGS10 evidence is unverified or has invalid units.")
    result = _run_adm_with_rate_percent(evidence.value_percent, rate_source="verified_dgs10_evidence", limitation="DGS10 is a nominal USD Treasury proxy for CAPM's risk-free rate, not a complete cost-of-capital refresh.")
    result["dgs10_evidence"] = evidence.to_dict()
    return result


def run_adm_with_hypothetical_dgs10(baseline_evidence: DGS10Evidence, scenario_rate_percent: float) -> dict[str, Any]:
    """Use the real ADM engine for a clearly labeled sensitivity, not historical evidence."""
    if not baseline_evidence.is_verified:
        raise RateEvidenceError("Hypothetical sensitivity requires a verified committed baseline DGS10 record.")
    return _run_adm_with_rate_percent(
        scenario_rate_percent,
        rate_source="hypothetical_dgs10_sensitivity",
        limitation="Hypothetical DGS10 sensitivity only; it is not a verified historical ALFRED observation or a complete cost-of-capital refresh.",
    )
