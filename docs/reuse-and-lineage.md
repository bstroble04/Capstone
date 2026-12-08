# Reuse and Lineage Record

## Scope

Only the Capstone repository was modified. `Project1` and `Project2` remain read-only source repositories. The copied files below are source-derived; original-project documents are evidence from their original project, not newly executed Capstone results.

| Source repository and commit | Original file/function | Capstone location | Change and reason |
|---|---|---|---|
| `bstroble04/Project1` `2f1584904549ef920b903e91432b7989c857ae0d` | `adm_integrated_model.py`: `run_model`, `wacc`, `dcf`, `validate_inputs` | `src/corporate/adm_integrated_model.py` | Copied unchanged; remains the only corporate statements/DCF engine. |
| Same | `adm_valuation_model.py`: `validation_results`, `run_workbench` | `src/corporate/adm_valuation_model.py` | One package-relative import repair; no financial logic changed. |
| Same | `adm_step6_validation.py`: `permitted_validation` | `src/corporate/adm_step6_validation.py` | Package-relative import repair only. The post-lock path is retained but is not used by Capstone Phase 1. |
| Same | `adm_step7_wacc_comparison.py`, `adm_step7_oct16_scenarios.py` | `src/corporate/` | Package-relative import repairs only; retained as source evidence/runners. |
| Same | `adm_model_documentation.md`, `adm_investment_committee_memo.md` | `docs/` | Copied as original Project 1 documentation; not updated as Capstone evidence. |
| `bstroble04/Project2` `00641a25e1c178c788f64c39fd7a492c0c24402b` | `project2_engine.py`: `run_project2_analysis`, `mandate_checks`, `fund_compliance_checks` | `src/investment/project2_engine.py` | Package-relative import repairs only; portfolio methodology unchanged. |
| Same | `project2_signal.py`: `fetch_dgs10_vintage`, `evaluate_dgs10_signal`, `unverified_signal` | `src/investment/project2_signal.py` | Copied unchanged; retains point-in-time exclusion and missing-vintage quarantine. |
| Same | `project2_fund_evidence.py`, `portfolio.py`, `prices.csv` | `src/investment/`, `data/source_project2/` | Copied unchanged. |
| Same | `tests/test_project2_engine.py` | `tests/test_project2_regression.py` | Imports changed only to point at Capstone packages. Assertions remain retained. |
| Same | `project2_point_in_time_signal.md`, `project2_data_lineage.md` | `docs/` | Copied as original Project 2 evidence. |

## New Capstone components

- `src/integration/dgs10_evidence.py` wraps the reused Project 2 signal logic in a serializable evidence record and persists actual retrieved-vintage snapshots separately from mock test fixtures.
- `src/integration/adm_rate_adapter.py` deep-copies Project 1 inputs, replaces only the risk-free rate and its dependent CAPM cost of equity, then calls Project 1's existing model/DCF/validation functions.
- `src/integration/integration_engine.py` joins the two components through the DGS10 evidence record while preserving analytical separation.
- `tests/test_integration.py` adds ordinary handoff, conversion, quarantine, source-preservation, and regression coverage.

## Evidence classification

Original Project 1/2 reports retain their original dates and conclusions. Newly executed Capstone evidence is limited to files created in `data/dgs10_snapshots/`, `outputs/phase2_baseline.json`, and results from the Capstone test run documented in `docs/phase2-validation.md`. No prior locked-prediction record was copied as the Capstone record, and no Capstone changed-input experiment has been executed.

## Final-status update

This record preserves the phase-specific evidence classification above. The Capstone locked changed-input experiment was subsequently completed in Phase 4. See the [Locked Changed-Input Record](locked-changed-input-record.md) and its [executed artifact](../outputs/locked_changed_input_dgs10_20261208T192624Z.json). This update does not retroactively change the original classification.
