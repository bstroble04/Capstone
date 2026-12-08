"""Streamlit rendering regression tests for the committed baseline presentation."""
from __future__ import annotations

import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).parents[1]


class AppRenderingTests(unittest.TestCase):
    def test_full_application_renders_baseline_without_exception(self):
        app = AppTest.from_file(str(ROOT / "app.py"))
        app.run(timeout=30)

        self.assertFalse(app.exception, [exception.value for exception in app.exception])
        self.assertEqual([tab.label for tab in app.tabs], [
            "1. Shared Rate Evidence",
            "2. ADM Valuation",
            "3. Endowment",
            "4. AI Evidence Review",
            "5. Committee Decision",
            "6. Locked Experiment",
        ])

        metrics = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(metrics["Facility headroom (2026)"], "$5,289.5m")
        self.assertEqual(metrics["Facility headroom (2030)"], "$855.8m")
        self.assertEqual(metrics["Net-return cushion"], "5.47 bps")
        self.assertEqual(metrics["Governance"], "COMMITTEE REVIEW REQUIRED")
        self.assertEqual(metrics["Implementation"], "DO NOT AUTHORIZE REBALANCE")
        self.assertEqual(metrics["ADM enterprise-value increase"], "$489.6m")
        self.assertEqual(metrics["ADM WACC decrease"], "28.85 bps")
        self.assertEqual(len(app.get("vega_lite_chart")), 2)

        successes = " ".join(message.value for message in app.success)
        warnings = " ".join(message.value for message in app.warning)
        captions = " ".join(message.value for message in app.caption)
        self.assertIn("APPROVED_FOR_LIMITED_EVIDENCE_REVIEW", successes)
        self.assertIn("human-corrected AI review", successes)
        self.assertIn("7 passed, 4 unverified, 0 failed", warnings)
        self.assertIn("DO NOT AUTHORIZE REBALANCE", warnings)
        self.assertIn("separate, non-additive valuations in USD millions; vertical axis starts at zero", captions)

    def test_rejected_manual_response_clears_autoloaded_approval(self):
        app = AppTest.from_file(str(ROOT / "app.py"))
        app.run(timeout=30)
        self.assertTrue(app.session_state["active_ai_evidence_review"])
        app.text_area(key="manual_ai_response").input("{}")
        app.button[2].click().run(timeout=30)

        self.assertFalse(app.exception, [exception.value for exception in app.exception])
        self.assertFalse(app.session_state["active_ai_evidence_review"])
        self.assertNotIn("loaded_correction", app.session_state)
        self.assertTrue(any("Committee packet incomplete" in error.value for error in app.error))
        self.assertFalse(any("Limited AI evidence review completed" in message.value for message in app.success))


if __name__ == "__main__":
    unittest.main()
