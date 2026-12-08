"""Synthetic fixtures only; none are actual AI output or a human challenge record."""
from __future__ import annotations

import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.ai.committee_review import build_evidence_packet, build_prompt, generate_committee_review
from src.ai.output_guard import committee_packet_complete, validate_committee_review
from src.ai.human_correction import PENDING, build_human_correction_artifact
from src.ai.review_artifact import evaluate_saved_review_for_baseline, load_approved_review_for_baseline, load_review_artifact, verify_source_artifact
from src.integration.baseline import run_committed_baseline


def valid_review() -> dict:
    text = ("DGS10 and E2 support a partial ADM rate update. ADM corporate valuation cannot establish the suitability, valuation, or risk of the ETF portfolio and does not determine ETF allocation weights. "
            "UNVERIFIED liquidity, issuer concentration, derivative exposure, and turnover require review. Passing financing validations do not eliminate financing risk because facility headroom is declining. "
            "Returns are not guarantee outcomes, negative residual value is not a literal price, and date-level DGS10 availability is not intraday evidence.")
    return {field: [{"classification": "qualitative_interpretation", "text": text, "evidence_ids": ["E9", "E8"]}] for field in (
        "evidence_assessment", "material_tensions", "qualitative_risks", "unsupported_assumptions", "missing_evidence", "decision_conditions", "potential_reversal_triggers", "limitations")}


class GuardTests(unittest.TestCase):
    def setUp(self): self.packet = build_evidence_packet()
    def test_valid_structured_response(self): self.assertTrue(validate_committee_review(valid_review(), self.packet)["accepted"])
    def test_malformed_response(self): self.assertFalse(validate_committee_review("not json", self.packet)["accepted"])
    def test_invented_identifier(self):
        review = valid_review(); review["limitations"][0]["evidence_ids"] = ["E404"]
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_incorrect_financial_claim(self):
        review = valid_review(); review["evidence_assessment"][0]["text"] += " The valuation is 999."
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_accurate_free_text_number_still_violates_the_output_format(self):
        review = valid_review(); review["evidence_assessment"][0]["text"] += " DGS10 is 5.1 percent."
        result = validate_committee_review(review, self.packet)
        self.assertFalse(result["accepted"])
        self.assertTrue(any("format violation" in error for error in result["errors"]))
    def test_dgs10_is_permitted_as_an_approved_identifier(self):
        self.assertTrue(validate_committee_review(valid_review(), self.packet)["accepted"])
    def test_prompt_clarifies_portfolio_level_liquidity_scope(self):
        prompt = build_prompt(self.packet)
        self.assertIn("assessed at the portfolio level", prompt)
        self.assertIn("not state that the portfolio threshold is independently imposed on every ETF", prompt)
        self.assertIn("date-level DGS10 availability is not intraday evidence", prompt)
    def test_financially_appropriate_adm_etf_scope_boundary_is_accepted(self):
        self.assertTrue(validate_committee_review(valid_review(), self.packet)["accepted"])
    def test_valid_evidence_identifiers_are_permitted_in_claim_text(self):
        review = valid_review(); review["limitations"][0]["text"] += " E8 and E9 state the same boundary."
        self.assertTrue(validate_committee_review(review, self.packet)["accepted"])
    def test_not_literal_negative_stock_price_is_permitted(self):
        review = valid_review(); review["limitations"][0]["text"] = review["limitations"][0]["text"].replace("not a literal price", "not a literal negative stock price")
        self.assertTrue(validate_committee_review(review, self.packet)["accepted"])
    def test_unauthorized_governance_authorization(self):
        review = valid_review(); review["decision_conditions"][0]["text"] += " Authorize rebalancing now."
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_adm_etf_representativeness_contradiction(self):
        review = valid_review(); review["qualitative_risks"][0]["text"] += " ADM represents the entire ETF portfolio."
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_governance_threshold_cannot_drive_adm_full_refresh(self):
        review = valid_review(); review["material_tensions"][0]["text"] += " The governance threshold determines the ADM full cost-of-capital refresh."
        result = validate_committee_review(review, self.packet)
        self.assertFalse(result["accepted"])
        self.assertTrue(any("Governance threshold" in error for error in result["errors"]))
    def test_correct_governance_denial_is_accepted_by_specific_check(self):
        review = valid_review(); review["material_tensions"][0]["text"] += " The endowment governance threshold does not determine ADM full cost-of-capital refresh."
        result = validate_committee_review(review, self.packet)
        self.assertTrue(result["accepted"])
    def test_correct_and_contradictory_governance_statements_are_rejected(self):
        review = valid_review(); review["material_tensions"][0]["text"] += " The endowment governance threshold does not determine ADM full cost-of-capital refresh."
        review["decision_conditions"][0]["text"] += " ADM full cost-of-capital refresh is required absent a governance trigger."
        result = validate_committee_review(review, self.packet)
        self.assertFalse(result["accepted"])
        self.assertTrue(any("Governance threshold" in error for error in result["errors"]))
    def test_unverified_as_verified(self):
        review = valid_review(); review["missing_evidence"][0] = {"classification": "verified_fact", "text": "The partial update leaves unverified evidence; ADM is not representative of the ETF portfolio, results are not guarantee outcomes, and negative residual value is not a literal stock price.", "evidence_ids": ["E7"]}
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_verified_fact_can_describe_e7_mixed_status(self):
        review = valid_review(); review["evidence_assessment"][0] = {"classification": "verified_fact", "text": "E7 contains mixed PASS and UNVERIFIED mandate evidence.", "evidence_ids": ["E7"]}
        self.assertTrue(validate_committee_review(review, self.packet)["accepted"])
    def test_unverified_mandate_cannot_be_called_satisfied(self):
        review = valid_review(); review["evidence_assessment"][0] = {"classification": "verified_fact", "text": "E7 contains mixed PASS and UNVERIFIED mandate evidence, but the liquidity requirement is satisfied.", "evidence_ids": ["E7"]}
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_unresolved_e7_question_about_future_verification_is_allowed(self):
        review = valid_review(); review["unsupported_assumptions"][0] = {"classification": "unresolved_question", "text": "Whether derivative exposure can be source-verified remains unresolved.", "evidence_ids": ["E7"]}
        self.assertTrue(validate_committee_review(review, self.packet)["accepted"])
    def test_e9_cannot_be_described_as_an_investment_policy(self):
        review = valid_review(); review["limitations"][0]["text"] += " The policy states this boundary."
        review["limitations"][0]["evidence_ids"] = ["E9"]
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_api_failure_is_safe(self):
        with patch.dict(os.environ, {"GENAI_API_KEY": "fixture", "PURDUE_GENAI_MODEL": "fixture-model"}, clear=False), patch("src.ai.committee_review.requests.post", side_effect=RuntimeError("fixture network failure")):
            result = generate_committee_review(self.packet)
        self.assertEqual(result["source"], "api_error")
    def test_manual_fallback_uses_same_guard(self):
        self.assertTrue(validate_committee_review(json.dumps(valid_review()), self.packet)["accepted"])
    def test_packet_is_incomplete_without_accepted_review(self):
        rejected = validate_committee_review("{}", self.packet)
        self.assertFalse(rejected["accepted"])
        self.assertFalse(committee_packet_complete(rejected))
        self.assertFalse(committee_packet_complete(None))
        self.assertFalse(committee_packet_complete(validate_committee_review(valid_review(), self.packet), student_approval_pending=True))
    def test_missing_required_limitations_are_rejected(self):
        review = valid_review()
        for field in review:
            review[field][0]["text"] = "This review has no required limitation language."
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_missing_date_level_limitation_is_rejected(self):
        review = valid_review()
        for field in review:
            review[field][0]["text"] = review[field][0]["text"].replace(" and date-level DGS10 availability is not intraday evidence.", "")
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_risk_limit_without_documented_policy_is_rejected(self):
        review = valid_review(); review["potential_reversal_triggers"][0]["text"] += " This creates a risk-limit breach."
        self.assertFalse(validate_committee_review(review, self.packet)["accepted"])
    def test_saved_review_artifact_loads_without_an_api_request(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "review.json"
            path.write_text(json.dumps({"api_response": {"raw_response": json.dumps(valid_review())}, "evidence_packet": self.packet}), encoding="utf-8")
            loaded = load_review_artifact(path)
        self.assertTrue(validate_committee_review(loaded["api_response"]["raw_response"], loaded["evidence_packet"])["accepted"])
    def test_pending_human_correction_is_never_live_or_committee_complete(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "source.json"
            source.write_text(json.dumps({"api_response": {"raw_response": json.dumps(valid_review())}, "evidence_packet": self.packet}), encoding="utf-8")
            correction = build_human_correction_artifact(source, valid_review(), [{"field": "limitations", "original_text": "Original text", "corrected_text": "Corrected text", "reason": "Student-documented correction", "evidence_ids": ["E9"]}], "Test-only assistance disclosure", PENDING)
            correction_path = Path(folder) / "correction.json"
            correction_path.write_text(json.dumps(correction), encoding="utf-8")
            loaded = load_review_artifact(correction_path)
        self.assertEqual(correction["record_type"], "proposed_corrected_ai_review_not_live_api")
        self.assertEqual(correction["original_raw_ai_response"], json.dumps(valid_review()))
        self.assertTrue(correction["guard"]["accepted"])
        self.assertFalse(correction["committee_packet_complete"])
        self.assertEqual(loaded["student_approval_status"], PENDING)
    def test_repository_relative_lineage_verifies_from_clone_root(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "outputs" / "ai_review" / "source.json"
            source.parent.mkdir(parents=True)
            source.write_text("source", encoding="utf-8")
            import hashlib
            record = {"source_artifact": "outputs/ai_review/source.json", "source_artifact_sha256": hashlib.sha256(source.read_bytes()).hexdigest()}
            self.assertTrue(verify_source_artifact(root, record)["verified"])

    def test_source_lineage_allows_only_git_line_ending_normalization(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "outputs" / "ai_review" / "source.json"
            source.parent.mkdir(parents=True)
            expected_content = b'{\r\n  "source": "artifact"\r\n}\r\n'
            source.write_bytes(expected_content.replace(b"\r\n", b"\n"))
            import hashlib
            record = {"source_artifact": "outputs/ai_review/source.json", "source_artifact_sha256": hashlib.sha256(expected_content).hexdigest()}
            result = verify_source_artifact(root, record)
            self.assertTrue(result["verified"])
            self.assertEqual(result["verification_mode"], "normalized_crlf")

    def test_finalized_approved_review_loads_for_matching_baseline_without_api(self):
        root = Path(__file__).parents[1]
        loaded = load_approved_review_for_baseline(root, run_committed_baseline())
        self.assertIsNotNone(loaded)
        self.assertTrue(loaded["guard"]["accepted"])
        self.assertEqual(loaded["record"]["student_approval_status"], "APPROVED_FOR_LIMITED_EVIDENCE_REVIEW")

    def test_mismatched_saved_review_is_not_auto_loaded(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            artifact_dir = root / "outputs" / "ai_review"
            artifact_dir.mkdir(parents=True)
            source = artifact_dir / "source.json"
            source.write_text("source", encoding="utf-8")
            import hashlib
            record = {
                "record_type": "finalized_corrected_ai_review_not_live_api",
                "student_approval_status": "APPROVED_FOR_LIMITED_EVIDENCE_REVIEW",
                "source_artifact": "outputs/ai_review/source.json",
                "source_artifact_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                "change_log": [],
                "evidence_packet": {**self.packet, "packet_version": "mismatched"},
                "finalized_corrected_response": json.dumps(valid_review()),
            }
            (artifact_dir / "finalized.json").write_text(json.dumps(record), encoding="utf-8")
            self.assertIsNone(load_approved_review_for_baseline(root, run_committed_baseline()))

    def test_selected_saved_artifact_requires_all_readiness_controls(self):
        root = Path(__file__).parents[1]
        finalized = load_review_artifact(root / "outputs" / "ai_review" / "finalized_correction_20261208T190042Z.json")
        result = evaluate_saved_review_for_baseline(root, finalized, run_committed_baseline())
        self.assertTrue(result["active_readiness"])
        self.assertTrue(result["baseline_matches"])
        self.assertTrue(result["lineage"]["verified"])
        self.assertTrue(result["guard"]["accepted"])

    def test_rejected_or_pending_saved_artifacts_cannot_establish_active_readiness(self):
        root = Path(__file__).parents[1]
        rejected = load_review_artifact(root / "outputs" / "ai_review" / "final_review_20261208T162747Z.json")
        rejected_result = evaluate_saved_review_for_baseline(root, rejected, run_committed_baseline())
        self.assertFalse(rejected_result["active_readiness"])
        pending = load_review_artifact(root / "outputs" / "ai_review" / "proposed_correction_20261208T185151Z.json")
        pending_result = evaluate_saved_review_for_baseline(root, pending, run_committed_baseline())
        self.assertFalse(pending_result["active_readiness"])
