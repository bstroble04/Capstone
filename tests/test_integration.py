"""Ordinary Phase 1 regression and integration tests; no changed-input experiment."""
from __future__ import annotations

import unittest
from copy import deepcopy
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from src.corporate import adm_integrated_model as adm
from src.corporate.adm_step6_validation import permitted_validation
from src.integration.adm_rate_adapter import RateEvidenceError, run_adm_with_dgs10
from src.integration.baseline import SNAPSHOT, VINTAGE_SNAPSHOT, load_committed_evidence, run_committed_baseline, verify_committed_snapshot
from src.integration.decision_recommendations import final_decision_record
from src.integration.dgs10_evidence import DGS10Evidence, evidence_from_frame
from src.integration.integration_engine import integrate
from src.integration.hypothetical_scenario import run_hypothetical_dgs10_scenario


ROOT = Path(__file__).parents[1]
PRICE_FILE = ROOT / "data" / "source_project2" / "prices.csv"


def verified_fixture() -> DGS10Evidence:
    frame = pd.DataFrame({"observation_date": ["2026-10-15"], "value": [5.10]})
    return evidence_from_frame(frame, date(2026, 10, 16), 5.00)


class CapstoneIntegrationTests(unittest.TestCase):
    def test_percentage_conversion_and_capm_translation(self):
        result = run_adm_with_dgs10(verified_fixture())
        self.assertAlmostEqual(result["capm"]["risk_free_rate_decimal"], 0.051)
        self.assertAlmostEqual(result["capm"]["cost_of_equity"], 0.051 + adm.INPUTS["beta"] * adm.INPUTS["equity_risk_premium"])

    def test_original_source_assumptions_are_not_mutated(self):
        original = deepcopy(adm.INPUTS)
        run_adm_with_dgs10(verified_fixture())
        self.assertEqual(adm.INPUTS, original)

    def test_handoff_is_material_and_components_remain_distinct(self):
        output = integrate(verified_fixture(), PRICE_FILE)
        self.assertEqual(output["shared_dgs10_evidence"]["value_percent"], 5.10)
        self.assertEqual(output["corporate_component"]["authorization"], "RATE-DEPENDENT VALUATION AVAILABLE")
        self.assertIn("does not alter ETF weights", output["integration_boundary"])
        self.assertEqual(output["endowment_component"]["analysis"]["inputs"]["tickers"], ["BIL", "IEF", "AGG", "VTI", "VXUS"])

    def test_missing_vintage_withholds_corporate_and_endowment_authorization(self):
        frame = pd.DataFrame({"observation_date": ["2026-10-17"], "value": [5.10]})
        evidence = evidence_from_frame(frame, date(2026, 10, 16), 5.00)
        self.assertEqual(evidence.record_kind, "mock_test_fixture")
        self.assertFalse(evidence.is_verified)
        with self.assertRaises(RateEvidenceError):
            run_adm_with_dgs10(evidence)
        output = integrate(evidence, PRICE_FILE)
        self.assertEqual(output["corporate_component"]["authorization"], "WITHHELD")
        self.assertEqual(output["endowment_component"]["authorization"], "DO NOT AUTHORIZE REBALANCE")

    def test_original_adm_permitted_validation_remains_available(self):
        record = permitted_validation()
        self.assertEqual(record["wacc_monotonic"]["result"], "PASS")
        self.assertEqual(record["terminal_growth_monotonic"]["result"], "PASS")

    def test_committed_baseline_uses_actual_snapshot_and_preserves_portfolio_constraints(self):
        baseline = run_committed_baseline()
        self.assertEqual(baseline["evidence"]["record_kind"], "actual_retrieved_evidence")
        self.assertEqual(baseline["evidence"]["decision_date"], "2026-10-16")
        self.assertEqual(baseline["evidence"]["value_percent"], 5.10)
        self.assertEqual(baseline["endowment"]["weights"], {"BIL": 0.70, "IEF": 0.0, "AGG": 0.0, "VTI": 0.20, "VXUS": 0.10})
        self.assertTrue(all(item["pass"] for item in baseline["adm_integrated_capstone"]["financial_statement_validation"].values()))

    def test_committed_snapshot_reconstructs_recorded_signal(self):
        verification = verify_committed_snapshot()
        self.assertTrue(verification["verified"])
        self.assertIn(verification["hash_verification_mode"], {"exact", "normalized_lf", "normalized_crlf"})
        evidence = verification["evidence"]
        self.assertEqual(evidence.observation_date, "2026-10-15")
        self.assertEqual(evidence.value_percent, 5.10)
        self.assertEqual(evidence.governance_decision, "COMMITTEE REVIEW REQUIRED")

    def test_snapshot_allows_only_newline_normalization(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            evidence = root / "evidence.json"
            vintage = root / "vintage.csv"
            evidence.write_bytes(SNAPSHOT.read_bytes())
            vintage.write_bytes(VINTAGE_SNAPSHOT.read_bytes().replace(b"\r\n", b"\n"))
            verification = verify_committed_snapshot(evidence, vintage)
            self.assertTrue(verification["verified"])
            self.assertEqual(verification["hash_verification_mode"], "normalized_crlf")

    def test_missing_or_altered_snapshot_is_quarantined(self):
        missing = load_committed_evidence(Path("missing-evidence.json"), Path("missing-vintage.csv"))
        self.assertFalse(missing.is_verified)
        self.assertEqual(integrate(missing, PRICE_FILE)["corporate_component"]["authorization"], "WITHHELD")
        self.assertEqual(integrate(missing, PRICE_FILE)["endowment_component"]["authorization"], "DO NOT AUTHORIZE REBALANCE")
        with TemporaryDirectory() as folder:
            root = Path(folder)
            evidence = root / "evidence.json"
            vintage = root / "vintage.csv"
            evidence.write_bytes(SNAPSHOT.read_bytes())
            vintage.write_bytes(VINTAGE_SNAPSHOT.read_bytes().replace(b"4.06", b"4.07", 1))
            altered = load_committed_evidence(evidence, vintage)
            self.assertFalse(altered.is_verified)
            self.assertEqual(integrate(altered, PRICE_FILE)["corporate_component"]["authorization"], "WITHHELD")

    def test_hypothetical_dgs10_sensitivity_uses_real_adm_engine_and_preserves_baseline(self):
        baseline_before = run_committed_baseline()
        scenario = run_hypothetical_dgs10_scenario(4.75)
        baseline_after = run_committed_baseline()
        self.assertEqual(baseline_before, baseline_after)
        self.assertAlmostEqual(scenario["hypothetical_adm"]["capm"]["risk_free_rate_decimal"], 0.0475)
        self.assertLess(scenario["hypothetical_adm"]["wacc"], baseline_before["adm_integrated_capstone"]["wacc"])
        self.assertGreater(scenario["hypothetical_adm"]["dcf"]["enterprise_value"], baseline_before["adm_integrated_capstone"]["enterprise_value"])
        self.assertTrue(all(item["pass"] for item in scenario["hypothetical_adm"]["financial_statement_validation"].values()))
        self.assertEqual(scenario["hypothetical_endowment_metrics"]["weights"], baseline_before["endowment"]["weights"])
        self.assertEqual(scenario["hypothetical_governance_decision"], "ELIGIBLE FOR COMMITTEE REVIEW")
        self.assertEqual(scenario["actual_financial_implementation_decision"], "DO NOT AUTHORIZE REBALANCE")

    def test_final_student_recommendation_cannot_override_deterministic_controls(self):
        decision = final_decision_record(run_committed_baseline())
        self.assertEqual(decision["financial_action"], "DEFER FINANCIAL IMPLEMENTATION")
        self.assertEqual(decision["system_use_disposition"], "REVISE FOR LIMITED HUMAN-SUPERVISED ANALYTICAL USE")
        self.assertEqual(decision["deterministic_governance"], "COMMITTEE REVIEW REQUIRED")
        self.assertEqual(decision["deterministic_implementation"], "DO NOT AUTHORIZE REBALANCE")
        self.assertFalse(decision["implementation_authorized"])


if __name__ == "__main__":
    unittest.main()
