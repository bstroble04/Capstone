"""Student final recommendations, separated from deterministic financial controls."""
from __future__ import annotations

from typing import Any


FINANCIAL_ACTION = "DEFER FINANCIAL IMPLEMENTATION"
SYSTEM_USE_DISPOSITION = "REVISE FOR LIMITED HUMAN-SUPERVISED ANALYTICAL USE"

RECONSIDERATION_CONDITIONS = (
    "Verify five-day liquidity, single-issuer limits, underlying derivatives, and portfolio turnover.",
    "Complete the Treasury-rate-triggered committee review.",
    "Independently reproduce the system and resolve contradictory AI reasoning before broader system approval.",
)

REVERSAL_TRIGGERS = (
    "Updated net return falls below the 6% target.",
    "Any mandate requirement fails.",
    "The system continues making unsupported financial claims after revisions.",
)


def final_decision_record(baseline: dict[str, Any]) -> dict[str, Any]:
    """Expose student recommendations without changing deterministic authorization."""
    return {
        "financial_action": FINANCIAL_ACTION,
        "system_use_disposition": SYSTEM_USE_DISPOSITION,
        "conditions_for_reconsideration": RECONSIDERATION_CONDITIONS,
        "reversal_triggers": REVERSAL_TRIGGERS,
        "deterministic_governance": baseline["evidence"]["governance_decision"],
        "deterministic_implementation": baseline["deterministic_decision_gates"]["endowment"],
        "implementation_authorized": False,
        "scope": "Student recommendation only; it cannot override deterministic financial or governance controls.",
    }
