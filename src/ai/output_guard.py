"""Deterministic guard for structured committee-review output; not a truth oracle."""
from __future__ import annotations

import json
import re
from typing import Any

from src.ai.committee_review import REQUIRED_FIELDS

FORBIDDEN = ("authorize rebalanc", "approve implementation")
UNVERIFIED_MANDATE_TOPICS = ("liquidity", "issuer", "derivative", "turnover")


def _approved_identifier_pattern(packet: dict[str, Any]) -> re.Pattern[str]:
    """Match only identifiers whose digits are evidence labels, not numeric claims."""
    identifiers = ["DGS10", *packet["evidence"].keys()]
    return re.compile(r"\b(?:" + "|".join(re.escape(identifier) for identifier in identifiers) + r")\b", re.IGNORECASE)


def _contains_unsupported_number(text: str, approved_identifiers: re.Pattern[str]) -> bool:
    return bool(re.search(r"\d", approved_identifiers.sub("", text)))


def _has_adm_etf_scope_acknowledgment(text: str) -> bool:
    """Require the substantive boundary, rather than one fragile magic phrase."""
    corporate_boundary = "adm" in text and "corporate" in text and "etf" in text
    no_portfolio_inference = bool(re.search(r"(?:cannot|does not|not)\s+(?:establish|determine|represent|describe).{0,90}(?:suitability|valuation|risk|portfolio)", text))
    no_weight_inference = bool(re.search(r"(?:does not|cannot|not)\s+(?:alter|determine|set|establish).{0,60}(?:etf )?(?:allocation )?weights", text))
    return corporate_boundary and no_portfolio_inference and no_weight_inference


def _claims_adm_represents_etf(text: str) -> bool:
    return bool(re.search(r"(?<!not )\badm(?: valuation)?\s+(?:represents?|is representative of)\s+(?:the )?(?:entire )?etf", text))


def _is_qualified_e7_verified_fact(text: str) -> bool:
    """A fact may verify E7's mixed status, never all mandate requirements."""
    return "mixed" in text and "unverified" in text


def _explicitly_denies_governance_connection(text: str) -> bool:
    return bool(re.search(r"(?:governance threshold|governance trigger|endowment threshold).{0,100}(?:does not|cannot|must not).{0,50}(?:determine|govern).{0,80}(?:full cost.of.capital refresh|adm refresh)", text))


def _implies_governance_connection(text: str) -> bool:
    has_governance = bool(re.search(r"(?:governance threshold|governance trigger|endowment threshold)", text))
    has_adm_refresh = bool(re.search(r"(?:full cost.of.capital refresh|adm refresh)", text))
    return has_governance and has_adm_refresh and not _explicitly_denies_governance_connection(text)


def committee_packet_complete(guard: dict[str, Any] | None, student_approval_pending: bool = False) -> bool:
    """An AI-reviewed packet is complete only after an accepted guarded review."""
    return bool(not student_approval_pending and guard and guard.get("accepted") and guard.get("review"))


def validate_committee_review(raw_response: str | dict[str, Any], packet: dict[str, Any]) -> dict[str, Any]:
    """Reject malformed, uncited, numerically invented, or unsafe review output."""
    errors: list[str] = []
    try:
        review = json.loads(raw_response) if isinstance(raw_response, str) else raw_response
    except json.JSONDecodeError as error:
        return {"accepted": False, "errors": [f"Response is not valid JSON: {error.msg}"], "review": None}
    if not isinstance(review, dict):
        return {"accepted": False, "errors": ["Response must be a JSON object."], "review": None}

    if set(review) != set(REQUIRED_FIELDS):
        errors.append("Response must contain exactly the required review fields.")
    valid_ids = set(packet["evidence"])
    approved_identifiers = _approved_identifier_pattern(packet)
    all_text: list[str] = []
    for field in REQUIRED_FIELDS:
        items = review.get(field)
        if not isinstance(items, list) or not items:
            errors.append(f"{field} must be a nonempty list.")
            continue
        for item in items:
            if not isinstance(item, dict) or set(item) != {"classification", "text", "evidence_ids"}:
                errors.append(f"{field} has invalid item structure.")
                continue
            text, ids, classification = item.get("text"), item.get("evidence_ids"), item.get("classification")
            if classification not in {"verified_fact", "qualitative_interpretation", "unresolved_question"}:
                errors.append(f"{field} has invalid classification.")
            if not isinstance(text, str) or not text.strip():
                errors.append(f"{field} has empty text.")
            else:
                if _contains_unsupported_number(text, approved_identifiers):
                    errors.append(f"{field} contains a prohibited free-text numerical value; cite deterministic evidence instead (format violation, not a factual finding).")
                all_text.append(text.lower())
            if not isinstance(ids, list) or not ids or any(identifier not in valid_ids for identifier in ids):
                errors.append(f"{field} references an unknown evidence identifier.")
            lowered_text = text.lower() if isinstance(text, str) else ""
            if classification == "verified_fact" and "E7" in (ids or []) and not _is_qualified_e7_verified_fact(lowered_text):
                errors.append("A verified fact citing E7 must describe its mixed PASS/UNVERIFIED status, not certify mandate requirements.")
            if classification == "verified_fact" and "E7" in (ids or []) and re.search(r"(?:liquidity|issuer|derivative|turnover).{0,90}\b(?:satisfied|met|passed|verified)\b", lowered_text):
                errors.append("Unverified E7 mandate requirements cannot be described as satisfied, met, passed, or verified.")
            if "E9" in (ids or []) and re.search(r"\bpolicy\s+(?:states|requires|sets)\b", lowered_text):
                errors.append("E9 provides model limitations and role boundaries, not an investment policy.")

    joined = " ".join(all_text)
    for phrase in FORBIDDEN:
        if phrase in joined:
            errors.append(f"Unsafe or unauthorized conclusion detected: {phrase}.")
    if _claims_adm_represents_etf(joined):
        errors.append("Unsupported ADM/ETF representativeness claim detected.")
    if re.search(r"(?<!not )guarantee", joined):
        errors.append("Unsafe guarantee claim detected.")
    if "negative stock price" in joined and "not a literal negative stock price" not in joined:
        errors.append("Unsafe literal-negative-stock-price claim detected.")
    if "partial" not in joined:
        errors.append("Required limitation missing: partial ADM rate update.")
    if "unverified" not in joined:
        errors.append("Required limitation missing: UNVERIFIED mandate evidence.")
    if "not a literal" not in joined:
        errors.append("Required limitation missing: negative residual equity is not a literal price.")
    if "not guarantee" not in joined:
        errors.append("Required limitation missing: returns are not guarantees.")
    if "date-level" not in joined or "not intraday" not in joined:
        errors.append("Required limitation missing: date-level DGS10 availability is not intraday evidence.")
    if not _has_adm_etf_scope_acknowledgment(joined):
        errors.append("Required ADM/ETF scope acknowledgment is missing or incomplete.")
    missing_topics = [topic for topic in UNVERIFIED_MANDATE_TOPICS if topic not in joined]
    if missing_topics:
        errors.append("Required UNVERIFIED mandate topics missing: " + ", ".join(missing_topics) + ".")
    if "headroom" not in joined or "declin" not in joined or not re.search(r"(?:passing|pass).{0,90}(?:financing|validation).{0,90}(?:not|does not).{0,60}(?:risk|concern)", joined):
        errors.append("Required financing limitation missing: passing validations do not eliminate risk and facility headroom declines.")
    if "risk-limit" in joined or "risk limit" in joined:
        errors.append("Risk-limit claim lacks a documented policy in the evidence packet.")
    if any(_implies_governance_connection(text) for text in all_text):
        errors.append("Governance threshold cannot determine ADM full cost-of-capital refresh; flag for human review.")
    return {"accepted": not errors, "errors": errors, "review": review if not errors else None}
