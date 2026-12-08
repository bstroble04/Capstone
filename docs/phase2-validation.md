# Phase 2 Validation Record

**AI-use disclosure:** AI assistance contributed to implementation and documentation. No Purdue GenAI Studio component has been connected or represented as completed.

**Educational-purpose disclosure:** This is educational coursework, not investment advice or an authorization to trade.

> **Historical-record note:** This document describes Phase 2 only. Later work is recorded in [AI validation and use](validation-and-ai-use.md), the [Locked Changed-Input Record](locked-changed-input-record.md), and [cold-run validation](cold-run-validation.md). The original test results and Phase 2 limitations below remain historical.

## Executed deterministic baseline

Command:

```powershell
python scripts\generate_baseline_output.py
```

The command used the committed actual-evidence snapshot, not a live API request, and wrote `outputs/phase2_baseline.json`.

- Decision date: October 16, 2026
- ALFRED vintage: October 16, 2026
- Latest eligible DGS10 observation: October 15, 2026
- DGS10: 5.10 percent per annum
- Verification: `AVAILABLE WITH DATE-LEVEL LIMITATION`
- Governance threshold: 5.00%; resulting gate: `COMMITTEE REVIEW REQUIRED`

The full values, source URL, normalized-vintage SHA-256, component results, and mandate checks are in the JSON artifact. This record does not represent a fresh market-data or full cost-of-capital refresh. Project 1's beta, ERP, debt cost, market capitalization, operating inputs, and terminal growth were retained; Project 2's committed historical ETF-price data ends September 30, 2026.

## Test execution

Commands:

```powershell
python -m unittest discover -s tests -v
python -m compileall -q app.py src scripts
python -m streamlit run app.py --server.headless true --server.port 8511
```

Results:

- Unit/integration suite: 18 tests passed.
- Compilation: passed.
- Streamlit server: started; a local HTTP request returned 200. This confirms startup only, not complete visual or interactive UI correctness.

Retained coverage:

- All 12 copied Project 2 tests were retained, with only import/data-path adaptations necessary inside Capstone.
- The applicable retained Project 1 `permitted_validation()` control runs through the Capstone test suite; it does not invoke the post-lock execution path.
- Six Capstone tests cover CAPM percentage conversion, source-input preservation, material handoff, missing-vintage quarantine, Project 1 permitted validation, and committed baseline constraints.

## Cross-component failure evidence

`test_missing_vintage_withholds_corporate_and_endowment_authorization` supplies an explicitly labeled `mock_test_fixture` with no eligible pre-decision observation. It verifies that the ADM rate-dependent valuation is withheld and that the endowment decision is `DO NOT AUTHORIZE REBALANCE`. It is a controlled test fixture, not actual ALFRED evidence.

## Unresolved items

- The Streamlit scenario controls are visibly reserved for future documented analysis. Phase 2 does not run or save hypothetical rates or changed-input experiments.
- The optional new-vintage retrieval is user initiated, clearly separated from the committed baseline, and does not replace it.
- The endowment component retains its existing UNVERIFIED evidence states for liquidity, company issuer concentration, underlying derivatives, and turnover without a prior allocation.
- The DGS10 vintage supports date-level availability only; no intraday claim is made.
- Purdue GenAI Studio, its guard, and its documented AI challenge/correction remain Phase 3 work.
