"""Prepare, but never approve, a transparent correction to the preserved Phase 3F review."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.ai.human_correction import PENDING, build_human_correction_artifact


def item(classification: str, text: str, evidence_ids: list[str]) -> dict:
    return {"classification": classification, "text": text, "evidence_ids": evidence_ids}


def proposed_review() -> dict:
    """Evidence-grounded qualitative correction; no final committee decision is included."""
    return {
        "evidence_assessment": [
            item("verified_fact", "The unified decision date is established.", ["E1"]),
            item("verified_fact", "E7 contains mixed PASS and UNVERIFIED mandate evidence.", ["E7"]),
        ],
        "material_tensions": [
            item("unresolved_question", "UNVERIFIED liquidity, issuer concentration, derivative exposure, and turnover evidence prevents complete mandate assessment.", ["E7"]),
            item("qualitative_interpretation", "DGS10 has separate ADM and endowment roles; the endowment governance threshold does not determine ADM full cost-of-capital refresh.", ["E9"]),
        ],
        "qualitative_risks": [
            item("qualitative_interpretation", "Passing ADM financing validation does not eliminate financing risk because facility headroom is declining.", ["E5"]),
            item("qualitative_interpretation", "ADM corporate valuation cannot establish suitability, valuation, or risk of the entire ETF portfolio and does not determine ETF allocation weights.", ["E8"]),
        ],
        "unsupported_assumptions": [
            item("unresolved_question", "Liquidity is a portfolio-level requirement; source-backed evidence for active ETF positions is needed to assess aggregate compliance and does not impose the threshold independently on every ETF.", ["E7"]),
            item("unresolved_question", "Aggregate company-issuer concentration cannot be assessed without the required holdings and issuer evidence.", ["E7"]),
        ],
        "missing_evidence": [
            item("unresolved_question", "UNVERIFIED liquidity, issuer concentration, derivative exposure, and turnover evidence remains outstanding.", ["E7"]),
        ],
        "decision_conditions": [
            item("unresolved_question", "Documented mandate evidence is required before any implementation decision.", ["E7"]),
        ],
        "potential_reversal_triggers": [
            item("unresolved_question", "No documented policy establishes a reversal condition in the supplied evidence.", ["E9"]),
        ],
        "limitations": [
            item("qualitative_interpretation", "The ADM rate update is partial; historical modeled returns are not guarantee outcomes; negative residual ADM equity is not a literal price; and date-level DGS10 availability is not intraday evidence.", ["E9"]),
            item("qualitative_interpretation", "E9 defines model limitations and the DGS10 role boundary, not an investment policy.", ["E9"]),
        ],
    }


if __name__ == "__main__":
    source = ROOT / "outputs" / "ai_review" / "final_review_20261208T162747Z.json"
    changes = [
        {"field": "decision_conditions", "original_text": "ADM’s partial rate update does not require a full cost-of-capital refresh absent a governance trigger.", "corrected_text": "Removed; the governance threshold does not determine ADM full cost-of-capital refresh.", "reason": "Remove the contradiction of the documented DGS10 role boundary.", "evidence_ids": ["E9"]},
        {"field": "material_tensions and potential_reversal_triggers", "original_text": "Issuer-concentration data for each active ETF to satisfy the 10% single-issuer limit is missing. / ADM’s risk-free rate, cost of equity, WACC and enterprise value were partially refreshed using the DGS10 observation dated 2026-10-15. / The declining facility headroom across 2026-2030 is a qualitative concern reflecting reduced liquidity buffer.", "corrected_text": "Rewritten as qualitative statements with evidence identifiers and without free-text values or years.", "reason": "Meet the format rule while preserving supported analysis.", "evidence_ids": ["E2", "E4", "E5", "E7"]},
        {"field": "limitations", "original_text": "No date-level versus intraday limitation was included.", "corrected_text": "Added: date-level DGS10 availability is not intraday evidence.", "reason": "Restore required E9 limitation.", "evidence_ids": ["E9"]},
        {"field": "potential_reversal_triggers and unsupported_assumptions", "original_text": "No risk-limit or reversal trigger is documented in the provided evidence; therefore none can be applied. / No documented reversal trigger or risk-limit is present in the evidence.", "corrected_text": "No documented policy establishes a reversal condition in the supplied evidence; aggregate issuer evidence remains unresolved.", "reason": "Remove unsupported E1 citations and distinguish missing policy from documented governance/mandate evidence.", "evidence_ids": ["E7", "E9"]},
        {"field": "unsupported_assumptions", "original_text": "Liquidity evidence for each active ETF to meet the five-day redemption requirement is missing.", "corrected_text": "Liquidity is portfolio-level; evidence for active ETF positions is needed to assess aggregate compliance, not to impose the threshold individually.", "reason": "Correct the portfolio-level liquidity scope without changing the mandate.", "evidence_ids": ["E7"]},
        {"field": "qualitative_risks and limitations", "original_text": "Supported financing, scope, return, residual-equity, and E9 statements were dispersed across the source response.", "corrected_text": "Retained financing-headroom, ADM/ETF scope, historical-return, residual-equity, partial-update, and E9 limitation statements in appropriate fields.", "reason": "Preserve useful evidence-grounded qualitative analysis without creating a committee decision.", "evidence_ids": ["E5", "E8", "E9"]},
    ]
    disclosure = "Codex prepared this proposed corrected artifact from the Phase 3F live response; ChatGPT-assisted review identified potential issues and supported brainstorming. The student has not approved these proposed corrections."
    record = build_human_correction_artifact(source, proposed_review(), changes, disclosure, PENDING)
    output = ROOT / "outputs" / "ai_review" / f"proposed_correction_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    output.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"RECORD={output}")
    print(f"GUARD_ACCEPTED={record['guard']['accepted']}")
    print(f"COMMITTEE_PACKET_COMPLETE={record['committee_packet_complete']}")
