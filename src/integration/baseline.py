"""Load and execute the committed deterministic Phase 2 baseline."""
from __future__ import annotations

import json
import hashlib
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from src.corporate import adm_integrated_model as adm
from src.integration.adm_rate_adapter import RateEvidenceError, run_adm_with_dgs10
from src.integration.dgs10_evidence import DGS10Evidence, SOURCE, UNITS
from src.integration.integration_engine import integrate
from src.investment.project2_engine import run_project2_analysis
from src.investment.project2_signal import SERIES_ID, SERIES_NAME, SOURCE_URL, evaluate_dgs10_signal


ROOT = Path(__file__).parents[2]
SNAPSHOT = ROOT / "data" / "dgs10_snapshots" / "dgs10_2026-10-16_evidence.json"
VINTAGE_SNAPSHOT = ROOT / "data" / "dgs10_snapshots" / "dgs10_2026-10-16_vintage.csv"
PRICE_FILE = ROOT / "data" / "source_project2" / "prices.csv"


def _newline_hashes(content: bytes) -> dict[str, str]:
    """Return exact and LF/CRLF-only equivalents of a serialized CSV."""
    normalized_lf = content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return {
        "exact": hashlib.sha256(content).hexdigest(),
        "normalized_lf": hashlib.sha256(normalized_lf).hexdigest(),
        "normalized_crlf": hashlib.sha256(normalized_lf.replace(b"\n", b"\r\n")).hexdigest(),
    }


def _quarantined_evidence(decision_date: str, reason: str) -> DGS10Evidence:
    """Return explicit non-authorizing evidence when a committed snapshot fails checks."""
    return DGS10Evidence(
        value_percent=None,
        units=UNITS,
        observation_date=None,
        vintage_date=decision_date,
        decision_date=decision_date,
        source=SOURCE,
        source_url=SOURCE_URL.format(series_id=SERIES_ID, vintage_date=decision_date),
        series_id=SERIES_ID,
        series_name=SERIES_NAME,
        verification_status="UNVERIFIED",
        governance_threshold_percent=5.0,
        governance_decision="DO NOT AUTHORIZE REBALANCE",
        availability_limitations=f"Committed DGS10 snapshot integrity check failed: {reason}",
        record_kind="committed_snapshot_integrity_failure",
    )


def verify_committed_snapshot(path: Path = SNAPSHOT, vintage_path: Path = VINTAGE_SNAPSHOT) -> dict[str, Any]:
    """Verify the committed CSV against its JSON record and reconstruct its signal.

    A matching hash proves only the committed file's integrity relative to the
    recorded digest.  It does not independently authenticate ALFRED.  Git's
    documented LF/CRLF checkout conversion is the only allowed hash fallback.
    """
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        evidence = DGS10Evidence(**record)
        content = vintage_path.read_bytes()
        if not evidence.raw_sha256:
            raise ValueError("evidence JSON is missing raw_sha256")
        hashes = _newline_hashes(content)
        mode = next((name for name, digest in hashes.items() if digest == evidence.raw_sha256), None)
        if mode is None:
            raise ValueError("vintage CSV SHA-256 does not match the recorded hash, including LF/CRLF normalization")
        frame = pd.read_csv(vintage_path)
        signal = evaluate_dgs10_signal(
            frame,
            date.fromisoformat(evidence.decision_date),
            evidence.governance_threshold_percent,
        )
        expected = {
            "value_percent": signal["value"],
            "observation_date": None if signal["observation_date"] is None else signal["observation_date"].isoformat(),
            "vintage_date": signal["vintage_date"].isoformat(),
            "decision_date": signal["decision_date"].isoformat(),
            "verification_status": signal["status"],
            "governance_decision": signal["decision"],
        }
        actual = {key: getattr(evidence, key) for key in expected}
        if actual != expected:
            raise ValueError("evidence JSON does not match the observation, cutoff, value, or governance signal reconstructed from the CSV")
        if evidence.units != UNITS or evidence.series_id != SERIES_ID or evidence.series_name != SERIES_NAME:
            raise ValueError("evidence JSON has inconsistent series identity or units")
        return {"verified": True, "evidence": evidence, "hash_verification_mode": mode, "hashes": hashes}
    except (OSError, ValueError, TypeError, json.JSONDecodeError, pd.errors.ParserError) as error:
        decision_date = "2026-10-16"
        try:
            decision_date = json.loads(path.read_text(encoding="utf-8")).get("decision_date", decision_date)
        except (OSError, ValueError, json.JSONDecodeError):
            pass
        return {"verified": False, "evidence": _quarantined_evidence(decision_date, str(error)), "reason": str(error)}


def load_committed_evidence(path: Path = SNAPSHOT, vintage_path: Path = VINTAGE_SNAPSHOT) -> DGS10Evidence:
    """Load verified committed evidence or return an explicit quarantined record."""
    return verify_committed_snapshot(path, vintage_path)["evidence"]


def mandate_statuses(portfolio: dict[str, Any]) -> dict[str, str]:
    return {item["Rule"]: item["Status"] for item in portfolio["checks"]}


def run_committed_baseline() -> dict[str, Any]:
    """Calculate baseline results using only committed data and copied engines."""
    evidence = load_committed_evidence()
    original_model = adm.run_model()
    original_dcf = adm.dcf(original_model)
    try:
        integrated = run_adm_with_dgs10(evidence)
    except RateEvidenceError as error:
        integrated = None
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
        "adm_integrated_capstone": ({
            "risk_free_rate": integrated["capm"]["risk_free_rate_decimal"],
            "cost_of_equity": integrated["capm"]["cost_of_equity"],
            "wacc": integrated["wacc"],
            "enterprise_value": integrated["dcf"]["enterprise_value"],
            "equity_value_per_share": integrated["dcf"]["per_share"],
            "financial_statement_validation": integrated["financial_statement_validation"],
            "facility_failures": integrated["dcf"].get("facility_failures", {}),
            "preserved_original_inputs": integrated["preserved_original_inputs"],
        } if integrated else {
            "authorization": "WITHHELD",
            "reason": "ADM rate-dependent valuation withheld because committed DGS10 evidence did not pass integrity verification.",
            "risk_free_rate": None,
            "cost_of_equity": None,
            "wacc": None,
            "enterprise_value": None,
            "equity_value_per_share": None,
            "financial_statement_validation": {},
            "facility_failures": {},
            "preserved_original_inputs": {},
        }),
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
