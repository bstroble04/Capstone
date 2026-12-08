"""Phase 2 Streamlit interface for deterministic Capstone evidence."""
from datetime import date
from pathlib import Path
import json

import pandas as pd
import streamlit as st

from src.integration.baseline import load_committed_evidence, run_committed_baseline
from src.integration.decision_recommendations import final_decision_record
from src.integration.dgs10_evidence import retrieve_and_snapshot
from src.ai.committee_review import api_configuration_status, build_evidence_packet, build_prompt, generate_committee_review
from src.ai.output_guard import committee_packet_complete, validate_committee_review
from src.ai.review_artifact import CORRECTION_RECORD_TYPES, evaluate_saved_review_for_baseline, load_approved_review_for_baseline, load_review_artifact, verify_source_artifact


ROOT = Path(__file__).parent
PRICE_FILE = ROOT / "data" / "source_project2" / "prices.csv"


def percent(value: float | None) -> str:
    return "—" if value is None else f"{value:.2%}"


def money(value: float | None) -> str:
    return "—" if value is None else f"${value:,.1f}m"


def clear_active_ai_review_state() -> None:
    """Prevent a new or failed review from inheriting earlier saved approval."""
    for key in (
        "ai_response", "ai_guard", "loaded_ai_artifact", "loaded_correction",
        "pending_student_approval", "active_ai_evidence_review", "ai_readiness_reason",
    ):
        st.session_state.pop(key, None)


@st.cache_data(show_spinner=False)
def committed_baseline() -> dict:
    """Use the committed evidence snapshot; no network/API credential is required."""
    return run_committed_baseline()


st.set_page_config(page_title="FIN 43900 Integrated Financial Analysis System", layout="wide")
st.title("Integrated Interest Rate Risk and Investment Decision System")
st.caption("Educational analysis only; not investment advice. AI-assisted development is disclosed in the README.")
st.info("Default mode uses the committed October 16, 2026 ALFRED snapshot. It does not retrieve current data or require credentials.")

with st.sidebar:
    st.header("Evidence and scenario controls")
    st.caption("Verified baseline evidence is distinct from hypothetical assumptions.")
    st.number_input("Hypothetical Treasury rate (%) — read-only", value=5.10, disabled=True,
                    help="The verified baseline is preserved. The completed hypothetical sensitivity is available in the Locked Experiment tab.")
    st.select_slider("Planning implementation cost (bps) — read-only", options=[0.0, 10.0, 20.0], value=10.0, disabled=True)
    st.caption("These controls intentionally do not create or save a new Locked Changed-Input experiment.")
    retrieve = st.checkbox("Retrieve a new ALFRED vintage (not the default)", value=False)
    if retrieve:
        st.warning("This is a new external retrieval. It will be labeled as newly retrieved evidence and does not replace the committed baseline.")
        new_date = st.date_input("New decision date", value=date.fromisoformat(load_committed_evidence().decision_date))
        if st.button("Retrieve and inspect evidence"):
            # User-initiated only; deterministic baseline remains unchanged.
            evidence = retrieve_and_snapshot(new_date, 5.0, ROOT / "data" / "dgs10_snapshots")  # pragma: no cover
            st.json(evidence.to_dict())  # pragma: no cover

baseline = committed_baseline()
evidence = baseline["evidence"]
original = baseline["adm_original_project_inputs"]
corporate = baseline["adm_integrated_capstone"]
endowment = baseline["endowment"]

# Load only a preserved, baseline-matching, human-approved correction. This path
# neither needs credentials nor sends a request to the live AI service.
if "ai_autoload_attempted" not in st.session_state:
    st.session_state["ai_autoload_attempted"] = True
    approved_saved_review = load_approved_review_for_baseline(ROOT, baseline)
    if approved_saved_review:
        approved_record = approved_saved_review["record"]
        st.session_state["ai_response"] = {
            "source": approved_record["record_type"],
            "raw_response": approved_record["finalized_corrected_response"],
            "student_approval_status": approved_record["student_approval_status"],
            "source_artifact": approved_record["source_artifact"],
        }
        st.session_state["ai_guard"] = approved_saved_review["guard"]
        st.session_state["loaded_ai_artifact"] = str(approved_saved_review["path"].relative_to(ROOT))
        st.session_state["loaded_correction"] = approved_record
        st.session_state["pending_student_approval"] = False
        st.session_state["active_ai_evidence_review"] = True
        st.session_state["ai_readiness_reason"] = "finalized approved correction matches the active baseline"

tabs = st.tabs([
    "1. Shared Rate Evidence",
    "2. ADM Valuation",
    "3. Endowment",
    "4. AI Evidence Review",
    "5. Committee Decision",
    "6. Locked Experiment",
])

with tabs[0]:
    st.subheader("Committed, verified DGS10 evidence")
    cols = st.columns(4)
    cols[0].metric("Treasury yield", f"{evidence['value_percent']:.2f}%")
    cols[1].metric("Observation date", evidence["observation_date"])
    cols[2].metric("Vintage date", evidence["vintage_date"])
    cols[3].metric("Decision date", evidence["decision_date"])
    st.dataframe(pd.DataFrame([{
        "Source": evidence["source"], "Series": evidence["series_id"], "Units": evidence["units"],
        "Verification status": evidence["verification_status"], "Threshold": f"{evidence['governance_threshold_percent']:.2f}%",
        "Governance decision": evidence["governance_decision"], "Record": evidence["record_kind"],
    }]), hide_index=True, width="stretch")
    st.write("The verified DGS10 value is converted from percent to decimal, then passed to ADM's CAPM risk-free-rate input. The existing ADM engine recalculates cost of equity, WACC, and DCF outputs.")
    st.caption(f"Provenance: {evidence['source_url']} | SHA-256 of normalized vintage: {evidence['raw_sha256']}")
    st.warning(evidence["availability_limitations"])

with tabs[1]:
    st.subheader("ADM corporate finance — original inputs vs. rate-integrated baseline")
    comparison = pd.DataFrame([
        {"Measure": "Risk-free rate", "Original Project 1": percent(original["risk_free_rate"]), "Capstone rate-integrated": percent(corporate["risk_free_rate"])},
        {"Measure": "CAPM cost of equity", "Original Project 1": percent(original["cost_of_equity"]), "Capstone rate-integrated": percent(corporate["cost_of_equity"])},
        {"Measure": "WACC", "Original Project 1": percent(original["wacc"]), "Capstone rate-integrated": percent(corporate["wacc"])},
        {"Measure": "Enterprise value", "Original Project 1": money(original["enterprise_value"]), "Capstone rate-integrated": money(corporate["enterprise_value"])},
        {"Measure": "Equity value per share", "Original Project 1": f"${original['equity_value_per_share']:.2f}", "Capstone rate-integrated": f"${corporate['equity_value_per_share']:.2f}"},
    ])
    st.dataframe(comparison, hide_index=True, width="stretch")
    st.caption("CAPM: risk-free rate + 0.61 beta × 4.14% ERP. Only the risk-free rate and dependent cost of equity changed.")
    st.write("Retained operating inputs include 2% revenue growth, 6.75% gross margin, $1,400m annual CapEx, 18% tax, and 2.5% terminal growth. Beta, ERP, debt cost, market capitalization, and all operating assumptions remain Project 1 assumptions.")
    validation = pd.DataFrame([{"Validation": name, "Status": "PASS" if check["pass"] else "FAIL"} for name, check in corporate["financial_statement_validation"].items()])
    st.dataframe(validation, hide_index=True, width="stretch")
    facility_headroom = corporate["financial_statement_validation"]["Liquidity facility within limit"]["values"]
    headroom = st.columns(2)
    headroom[0].metric("Facility headroom (2026)", money(facility_headroom[2026]))
    headroom[1].metric("Facility headroom (2030)", money(facility_headroom[2030]))
    st.warning("Facility headroom declines across the forecast. Passing financing validation checks does not eliminate financing risk.")
    enterprise_value_chart = pd.DataFrame({
        "Valuation": ["Original ADM", "Integrated Baseline"],
        "Enterprise value (USD millions)": [original["enterprise_value"], corporate["enterprise_value"]],
    })
    st.caption("Enterprise-value comparison — separate, non-additive valuations in USD millions; vertical axis starts at zero.")
    st.vega_lite_chart(
        enterprise_value_chart,
        {
            "mark": {"type": "bar"},
            "encoding": {
                "x": {"field": "Valuation", "type": "nominal", "title": "Valuation"},
                "y": {
                    "field": "Enterprise value (USD millions)",
                    "type": "quantitative",
                    "scale": {"zero": True},
                    "axis": {"title": "Enterprise value (USD millions)"},
                },
            },
        },
        width="stretch",
    )
    st.caption("Negative residual equity value per share is a modeled enterprise-to-equity valuation residual, not a literal negative stock price.")
    st.warning("This is a partial interest-rate update, not a complete refresh of ADM's cost of capital. ADM is corporate-specific and is not representative of the endowment ETF portfolio.")

with tabs[2]:
    st.subheader("Scholarship endowment — retained Project 2 baseline")
    st.write("$50m endowment | $2m annual scholarship requirement | 6% net annual return objective | minimum 4% BIL reserve")
    metrics = st.columns(5)
    metrics[0].metric("Expected gross return", percent(endowment["expected_return_gross"]))
    metrics[1].metric("Expected net return", percent(endowment["expected_return_net"]))
    metrics[2].metric("Annualized volatility", percent(endowment["annualized_volatility"]))
    metrics[3].metric("BIL reserve", percent(endowment["reserve_weight"]))
    metrics[4].metric("Net-return cushion", f"{(endowment['expected_return_net'] - 0.06) * 10_000:.2f} bps")
    st.caption(f"Retained planning implementation-cost assumption: {endowment['implementation_cost_bps']:.0f} bps.")
    allocation = pd.DataFrame([{"ETF": ticker, "Weight": weight} for ticker, weight in endowment["weights"].items()])
    st.dataframe(allocation.assign(Weight=allocation["Weight"].map(percent)), hide_index=True, width="stretch")
    st.vega_lite_chart(
        allocation,
        {
            "mark": {"type": "bar"},
            "encoding": {
                "x": {"field": "ETF", "type": "nominal", "title": "ETF"},
                "y": {
                    "field": "Weight",
                    "type": "quantitative",
                    "scale": {"domain": [0, 1], "zero": True},
                    "axis": {"title": "Portfolio weight", "format": ".0%"},
                },
            },
        },
        width="stretch",
    )
    st.subheader("Mandate evidence")
    st.dataframe(pd.DataFrame(endowment["mandate_checks"]), hide_index=True, width="stretch")
    unverified_requirements = [item["Rule"] for item in endowment["mandate_checks"] if item["Status"] == "UNVERIFIED"]
    mandate_counts = pd.Series([item["Status"] for item in endowment["mandate_checks"]]).value_counts()
    st.warning(f"Mandate evidence: {mandate_counts.get('PASS', 0)} passed, {mandate_counts.get('UNVERIFIED', 0)} unverified, {mandate_counts.get('FAIL', 0)} failed. Zero failed checks does not establish full mandate compliance while required evidence is unverified.")
    st.write("Outstanding requirements:")
    for requirement in unverified_requirements:
        st.write("- " + requirement)
    st.caption("BIL is a Treasury bill ETF, not literal cash. Historical modeled returns are not guarantees of future returns.")
    st.caption("This annualized historical return and volatility analysis does not independently establish ten-year scholarship-spending sustainability.")
    st.warning(f"Governance status: {evidence['governance_decision']}. Modeled return feasibility is not implementation authorization; UNVERIFIED required evidence remains unresolved.")

with tabs[3]:
    st.subheader("Guarded Purdue GenAI Studio evidence review")
    config = api_configuration_status()
    st.write({"API configured": config["configured"], "Model identifier": config["model"] or "Not configured", "Endpoint": config["endpoint"], "Backend": config["backend"]})
    packet = build_evidence_packet(baseline)
    st.caption("The reviewer is required to complete the AI-reviewed committee packet; deterministic financial evidence remains independently available.")
    saved_folder = ROOT / "outputs" / "ai_review"
    saved_artifacts = sorted(saved_folder.glob("*.json"), reverse=True) if saved_folder.exists() else []
    selected_artifact = st.selectbox("Saved AI review artifact", [""] + [str(path.relative_to(ROOT)) for path in saved_artifacts], format_func=lambda value: value or "Select a saved artifact")
    if st.button("Load saved AI review artifact", disabled=not selected_artifact):
        clear_active_ai_review_state()
        try:
            saved_record = load_review_artifact(ROOT / selected_artifact)
            is_correction = saved_record.get("record_type") in CORRECTION_RECORD_TYPES
            response_key = "finalized_corrected_response" if saved_record.get("record_type") == "finalized_corrected_ai_review_not_live_api" else "human_corrected_response"
            saved_response = ({"source": saved_record["record_type"], "raw_response": saved_record[response_key], "student_approval_status": saved_record["student_approval_status"], "source_artifact": saved_record["source_artifact"]} if is_correction else saved_record["api_response"])
            evaluation = evaluate_saved_review_for_baseline(ROOT, saved_record, baseline)
            st.session_state["ai_response"] = saved_response
            st.session_state["ai_guard"] = evaluation["guard"]
            st.session_state["loaded_ai_artifact"] = selected_artifact
            st.session_state["loaded_correction"] = saved_record if is_correction else None
            st.session_state["pending_student_approval"] = is_correction and saved_record["student_approval_status"] not in {"APPROVED_BY_STUDENT", "APPROVED_FOR_LIMITED_EVIDENCE_REVIEW"}
            st.session_state["active_ai_evidence_review"] = evaluation["active_readiness"]
            st.session_state["ai_readiness_reason"] = evaluation["reason"]
        except (OSError, ValueError, json.JSONDecodeError) as error:
            st.error(f"Could not load saved AI review artifact: {error}")
    if st.button("Request AI evidence review", disabled=not config["configured"]):
        clear_active_ai_review_state()
        response = generate_committee_review(packet)
        st.session_state["pending_student_approval"] = False
        st.session_state["ai_response"] = response
        if "raw_response" in response:
            st.session_state["ai_guard"] = validate_committee_review(response["raw_response"], packet)
        else:
            st.session_state["ai_guard"] = {"accepted": False, "errors": [response.get("error", "No AI response available.")], "review": None}
    st.markdown("**Manual fallback** — paste an actual externally generated JSON response; it receives the same guard and is labeled manually supplied.")
    manual = st.text_area("Manual AI response JSON", key="manual_ai_response")
    fallback_reason = st.text_input("Fallback reason", placeholder="Example: API key unavailable or API request failed")
    manual_model = st.text_input("Actual external tool/model identifier", placeholder="Record the real tool and model used")
    manual_date = st.text_input("Actual interaction date and time", placeholder="Record the actual date/time and time zone")
    if st.button("Validate manually supplied response"):
        clear_active_ai_review_state()
        result = validate_committee_review(manual, packet)
        st.session_state["pending_student_approval"] = False
        st.session_state["ai_response"] = {"source": "manual_supplied", "model": manual_model or "NOT PROVIDED", "interaction_date": manual_date or "NOT PROVIDED", "fallback_reason": fallback_reason or "NOT PROVIDED", "raw_response": manual}
        st.session_state["ai_guard"] = result
        st.session_state["active_ai_evidence_review"] = False
        st.session_state["ai_readiness_reason"] = "Manually supplied output requires separate documented human review and cannot inherit saved-artifact approval."
    response = st.session_state.get("ai_response")
    guard = st.session_state.get("ai_guard")
    if response:
        if st.session_state.get("loaded_ai_artifact"):
            loaded_status = response.get("student_approval_status")
            if st.session_state.get("active_ai_evidence_review") and loaded_status == "APPROVED_FOR_LIMITED_EVIDENCE_REVIEW":
                st.success(f"Loaded preserved, human-corrected AI review: {st.session_state['loaded_ai_artifact']}. It matches the active baseline, passed fresh guard validation, and is approved for limited evidence review only.")
            else:
                st.caption(f"Loaded saved artifact: {st.session_state['loaded_ai_artifact']}. It is available for inspection but cannot establish active evidence-review readiness: {st.session_state.get('ai_readiness_reason', 'human review remains pending')}.")
        correction = st.session_state.get("loaded_correction")
        if correction:
            is_limited_approval = bool(st.session_state.get("active_ai_evidence_review"))
            (st.success if is_limited_approval else st.warning)("This corrected review is approved for limited evidence-review use only; it does not authorize financial implementation or complete the committee packet." if is_limited_approval else "This is a proposed corrected review, not unmodified live AI output. Student approval is required before it can complete the AI evidence-review requirement.")
            with st.expander("Proposed correction history"):
                st.json({"source_lineage": verify_source_artifact(ROOT, correction), "source_artifact": correction["source_artifact"], "source_artifact_sha256": correction["source_artifact_sha256"], "student_approval_status": correction["student_approval_status"], "assistance_disclosure": correction["assistance_disclosure"], "change_log": correction["change_log"], "finalization_change_log": correction.get("finalization_change_log", [])})
        st.write({key: value for key, value in response.items() if key not in {"prompt", "raw_response"}})
        if response.get("raw_response"):
            if guard and guard.get("accepted"): st.json(guard["review"])
            else: st.code(response["raw_response"], language="json")
    if guard:
        (st.success if guard["accepted"] else st.error)("Guard accepted review." if guard["accepted"] else "Guard rejected review: " + "; ".join(guard["errors"]))
    else:
        st.warning("Committee packet incomplete: no accepted AI evidence review exists.")
    with st.expander("Exact evidence-grounded prompt"):
        st.code(build_prompt(packet), language="text")

with tabs[4]:
    st.subheader("Committee decision: deterministic gates and final student recommendations")
    st.dataframe(pd.DataFrame([
        {"Area": "ADM corporate valuation", "Current deterministic state": baseline["deterministic_decision_gates"]["corporate"], "Boundary": "Rate-dependent DCF is available; it remains corporate-specific."},
        {"Area": "Endowment allocation", "Current deterministic state": baseline["deterministic_decision_gates"]["endowment"], "Boundary": "Governance review and unverified mandate evidence prevent authorization."},
        {"Area": "Shared rate evidence", "Current deterministic state": evidence["governance_decision"], "Boundary": "A shared rate record does not merge the two investment conclusions."},
    ]), hide_index=True, width="stretch")
    ai_guard = st.session_state.get("ai_guard")
    pending_student_approval = st.session_state.get("pending_student_approval", False)
    loaded_correction = st.session_state.get("loaded_correction") or {}
    active_ai_evidence_review = st.session_state.get("active_ai_evidence_review", False)
    st.subheader("Deterministic financial controls")
    control_columns = st.columns(2)
    control_columns[0].metric("Governance", evidence["governance_decision"])
    control_columns[1].metric("Implementation", baseline["deterministic_decision_gates"]["endowment"])
    st.subheader("AI evidence-review status")
    if pending_student_approval:
        st.error("Committee packet incomplete: proposed correction is pending student approval.")
    elif active_ai_evidence_review and loaded_correction.get("student_approval_status") == "APPROVED_FOR_LIMITED_EVIDENCE_REVIEW":
        st.success("Limited AI evidence review completed: APPROVED_FOR_LIMITED_EVIDENCE_REVIEW. This preserved, human-corrected review does not complete financial authorization or outstanding committee requirements.")
    else:
        st.error("Committee packet incomplete: no accepted AI review." if not committee_packet_complete(ai_guard, pending_student_approval) else "AI review is guard-accepted; human review remains required.")
    decision = final_decision_record(baseline)
    st.subheader("Final student recommendations")
    st.write("Financial action: **" + decision["financial_action"] + "**")
    st.write("System-use disposition: **" + decision["system_use_disposition"] + "**")
    st.warning("These are student recommendations, not actual committee approval or implementation authorization. The deterministic implementation state remains **" + decision["deterministic_implementation"] + "**.")
    st.write("Conditions for reconsideration:")
    st.dataframe(pd.DataFrame({"Condition": decision["conditions_for_reconsideration"]}), hide_index=True, width="stretch")
    st.write("Reversal triggers:")
    st.dataframe(pd.DataFrame({"Trigger": decision["reversal_triggers"]}), hide_index=True, width="stretch")
    st.caption("Full rationale: docs/decision-memo.md. " + decision["scope"])
    st.caption(baseline["deterministic_decision_gates"]["boundary"])

with tabs[5]:
    st.subheader("Locked Changed-Input Experiment")
    scenario_files = sorted(ROOT.glob("outputs/locked_changed_input_dgs10_*.json"), reverse=True)
    if not scenario_files:
        st.warning("No executed locked changed-input artifact is available.")
    else:
        scenario_record = json.loads(scenario_files[0].read_text(encoding="utf-8"))
        scenario = scenario_record["scenario"]
        scenario_adm = scenario["hypothetical_adm"]
        scenario_endowment = scenario["hypothetical_endowment_metrics"]
        st.warning("Hypothetical sensitivity only. It does not replace verified ALFRED evidence or authorize implementation.")
        st.caption(f"Artifact: {scenario_files[0].relative_to(ROOT)} | Executed: {scenario_record['executed_at_utc']}")
        comparison = pd.DataFrame([
            {"Measure": "DGS10", "Verified baseline": f"{scenario['verified_baseline']['evidence']['value_percent']:.2f}%", "Hypothetical": f"{scenario['scenario_assumptions']['scenario_rate_percent']:.2f}%"},
            {"Measure": "ADM WACC", "Verified baseline": percent(scenario['verified_baseline']['adm_integrated_capstone']['wacc']), "Hypothetical": percent(scenario_adm['wacc'])},
            {"Measure": "ADM enterprise value", "Verified baseline": money(scenario['verified_baseline']['adm_integrated_capstone']['enterprise_value']), "Hypothetical": money(scenario_adm['dcf']['enterprise_value'])},
            {"Measure": "Endowment net return", "Verified baseline": percent(scenario['verified_baseline']['endowment']['expected_return_net']), "Hypothetical": percent(scenario_endowment['expected_return_net'])},
            {"Measure": "Endowment volatility", "Verified baseline": percent(scenario['verified_baseline']['endowment']['annualized_volatility']), "Hypothetical": percent(scenario_endowment['annualized_volatility'])},
        ])
        st.dataframe(comparison, hide_index=True, width="stretch")
        value_increase = scenario_adm["dcf"]["enterprise_value"] - scenario["verified_baseline"]["adm_integrated_capstone"]["enterprise_value"]
        wacc_decrease_bps = (scenario["verified_baseline"]["adm_integrated_capstone"]["wacc"] - scenario_adm["wacc"]) * 10_000
        changed_metrics = st.columns(2)
        changed_metrics[0].metric("ADM enterprise-value increase", money(value_increase))
        changed_metrics[1].metric("ADM WACC decrease", f"{wacc_decrease_bps:.2f} bps")
        st.caption("Endowment returns, volatility, and weights remain unchanged because the hypothetical DGS10 sensitivity updates ADM's CAPM risk-free rate only; it does not replace the endowment's historical ETF-return inputs.")
        st.caption(f"Original prediction commit: {scenario_record['prediction_commit']} | Full record: docs/locked-changed-input-record.md")
        st.write("Hypothetical governance result: **" + scenario["hypothetical_governance_decision"] + "**")
        st.write("Actual financial implementation status: **" + scenario["actual_financial_implementation_decision"] + "**")
        st.dataframe(pd.DataFrame([{"ETF": ticker, "Hypothetical weight": percent(weight)} for ticker, weight in scenario_endowment["weights"].items()]), hide_index=True, width="stretch")
