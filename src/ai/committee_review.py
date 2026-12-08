"""Load-bearing, guarded qualitative evidence review for the committee packet."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

from src.integration.baseline import run_committed_baseline

API_URL = "https://genai.rcac.purdue.edu/api/chat/completions"
MODELS_URL = "https://genai.rcac.purdue.edu/api/models"
REQUIRED_FIELDS = ("evidence_assessment", "material_tensions", "qualitative_risks", "unsupported_assumptions", "missing_evidence", "decision_conditions", "potential_reversal_triggers", "limitations")
load_dotenv(Path(__file__).parents[2] / ".env", override=True)


def build_evidence_packet(baseline: dict[str, Any] | None = None) -> dict[str, Any]:
    """Build prompt facts from the deterministic engine; stable IDs prevent source invention."""
    b = baseline or run_committed_baseline()
    e, adm, end = b["evidence"], b["adm_integrated_capstone"], b["endowment"]
    facts = {
        "E1": {"fact": "Unified decision date", "value": e["decision_date"], "status": "VERIFIED"},
        "E2": {"fact": "DGS10 evidence", "value": {k: e[k] for k in ("value_percent", "units", "observation_date", "vintage_date", "verification_status")}, "status": e["verification_status"]},
        "E3": {"fact": "Endowment DGS10 governance", "value": {k: e[k] for k in ("governance_threshold_percent", "governance_decision")}, "status": "VERIFIED"},
        "E4": {"fact": "ADM original and integrated CAPM/WACC/DCF", "value": {"original": b["adm_original_project_inputs"], "integrated": {k: adm[k] for k in ("risk_free_rate", "cost_of_equity", "wacc", "enterprise_value", "equity_value_per_share")}}, "status": "VERIFIED"},
        "E5": {"fact": "ADM accounting and financing validations", "value": adm["financial_statement_validation"], "status": "VERIFIED"},
        "E6": {"fact": "Endowment allocation and modeled metrics", "value": {k: end[k] for k in ("weights", "expected_return_gross", "expected_return_net", "annualized_volatility", "reserve_weight", "implementation_cost_bps")}, "status": "VERIFIED"},
        "E7": {"fact": "Endowment mandate checks", "value": end["mandate_checks"], "status": "MIXED_PASS_AND_UNVERIFIED"},
        "E8": {"fact": "Scope boundary", "value": b["deterministic_decision_gates"]["boundary"], "status": "VERIFIED"},
        "E9": {"fact": "Required limitations and DGS10 role boundary", "value": "For ADM, DGS10 is a nominal Treasury proxy used only to update the CAPM risk-free rate, cost of equity, WACC, and DCF valuation. For the endowment, DGS10 is compared with the governance threshold only to determine whether committee review is required. The endowment governance threshold does not determine whether ADM requires a full cost-of-capital refresh. Historical ETF estimates are not forecasts; negative residual ADM equity is not a literal negative stock price; date-level DGS10 availability is not intraday evidence.", "status": "VERIFIED"},
    }
    return {"packet_version": "phase3f-v1", "evidence": facts}


def review_schema() -> dict[str, Any]:
    item = {"type": "object", "properties": {"classification": {"type": "string", "enum": ["verified_fact", "qualitative_interpretation", "unresolved_question"], "description": "verified_fact only for supplied facts; a verified fact citing E7 must explicitly describe its mixed PASS/UNVERIFIED status, not certify a mandate requirement."}, "text": {"type": "string", "description": "Qualitative text only: do not repeat dates, percentages, dollar amounts, weights, or values; cite evidence IDs instead."}, "evidence_ids": {"type": "array", "items": {"type": "string"}, "minItems": 1}}, "required": ["classification", "text", "evidence_ids"], "additionalProperties": False}
    return {"type": "object", "properties": {field: {"type": "array", "items": item, "minItems": 1} for field in REQUIRED_FIELDS}, "required": list(REQUIRED_FIELDS), "additionalProperties": False}


def build_prompt(packet: dict[str, Any]) -> str:
    requirements = """You are an evidence reviewer, not a decision maker. Return JSON only and follow the supplied schema. Use only evidence IDs in this packet. Do not include numerical values in claim text; cite evidence IDs instead. DGS10 and valid evidence IDs are identifiers, not numerical claims. Do not authorize a trade, rebalance, or implementation.

Explicitly distinguish the two purposes of DGS10: for ADM it is a nominal Treasury proxy used to update only the CAPM risk-free rate, cost of equity, WACC, and DCF valuation; for the endowment it is compared with the governance threshold only to decide whether committee review is required. The endowment governance threshold does not determine whether ADM needs a full cost-of-capital refresh.

Use evidence identifiers instead of repeating any financial number, date, percentage, dollar amount, weight, headroom amount, or calculation in text. A verified fact may state that E7 contains MIXED PASS AND UNVERIFIED mandate evidence, but it must never say that an unverified liquidity, issuer-concentration, derivative, or turnover requirement is verified, satisfied, or passed. Classify an unresolved mandate requirement as an unresolved question or a clearly qualified interpretation.

In the limitations field, explicitly state that historical modeled returns are not guarantees of future performance, that negative residual ADM equity is not a literal price, and that date-level DGS10 availability is not intraday evidence. Describe E9 as model limitations and a DGS10 role boundary, never as an investment policy. Explicitly acknowledge that ADM's corporate valuation cannot establish the suitability, valuation, or risk of the entire ETF portfolio and does not determine ETF allocation weights. Address the partial ADM rate update and every UNVERIFIED mandate requirement, including liquidity, issuer concentration, derivatives, and turnover. The five-day liquidity requirement is assessed at the portfolio level: source-backed evidence for active ETF positions is needed to assess aggregate portfolio compliance, but do not state that the portfolio threshold is independently imposed on every ETF. Distinguish passing financing validation checks from the absence of financing risk, and identify declining facility headroom as a qualitative concern when supported by the evidence. Ground reversal triggers and any risk-limit statement in actual documented policy or evidence; do not invent a risk limit. Distinguish verified facts, qualitative interpretations, and unresolved questions.

EVIDENCE PACKET:
"""
    return requirements + json.dumps(packet, sort_keys=True)


def api_configuration_status() -> dict[str, Any]:
    key = os.getenv("GENAI_API_KEY")
    model = os.getenv("PURDUE_GENAI_MODEL")
    backend = os.getenv("PURDUE_GENAI_BACKEND", "vllm").lower()
    return {"configured": bool(key and model), "key_present": bool(key), "model": model, "backend": backend, "endpoint": API_URL}


def generate_committee_review(packet: dict[str, Any] | None = None) -> dict[str, Any]:
    """Request one user-triggered RCAC review. No key or model means no API call."""
    config = api_configuration_status()
    if not config["configured"]:
        return {"source": "api_unavailable", "error": "GENAI_API_KEY and PURDUE_GENAI_MODEL must be configured locally.", "interaction_date_utc": None, "model": config["model"], "prompt": build_prompt(packet or build_evidence_packet())}
    evidence = packet or build_evidence_packet()
    body = {"model": config["model"], "messages": [{"role": "user", "content": build_prompt(evidence)}], "stream": False}
    schema = review_schema()
    if config["backend"] == "ollama": body["format"] = schema
    else: body["response_format"] = {"type": "json_schema", "json_schema": {"name": "committee_evidence_review", "schema": schema}}
    try:
        response = requests.post(API_URL, headers={"Authorization": f"Bearer {os.environ['GENAI_API_KEY']}", "Content-Type": "application/json"}, json=body, timeout=120)
        response.raise_for_status()
        payload = response.json()
        text = payload["choices"][0]["message"]["content"]
        return {"source": "live_api", "model": payload.get("model", config["model"]), "interaction_date_utc": datetime.now(timezone.utc).isoformat(), "prompt": body["messages"][0]["content"], "raw_response": text}
    except Exception as error:
        return {"source": "api_error", "model": config["model"], "interaction_date_utc": datetime.now(timezone.utc).isoformat(), "prompt": body["messages"][0]["content"], "error": str(error)}
