# Final Financial and System-Use Recommendations

**Generative AI disclosure:** Generative AI was used to assist with code development, financial model integration, debugging, validation, qualitative evidence review, brainstorming, and documentation. AI-generated conclusions were challenged and corrected through human review and deterministic safeguards.

**Student responsibility and educational-use disclosure:** The financial analysis and final decisions are my own. This project was developed for educational purposes and does not constitute investment advice.

**Financial decision date:** October 16, 2026. **Project execution and documentation dates:** December 2026. The later project dates describe work performed after the decision-date baseline was preserved; they do not replace its historical evidence.

## Executive Summary and Committee Ask

**Student financial recommendation: DEFER FINANCIAL IMPLEMENTATION.**

**Student system-use disposition: REVISE FOR LIMITED HUMAN-SUPERVISED ANALYTICAL USE.**

The committee is asked to consider the proposed scholarship-endowment fund mix, the integrated ADM corporate-finance analysis, the preserved shared-rate evidence, and the documented system controls. The recommendation is not an approval to trade, rebalance, or implement. The verified baseline continues to require committee review and reports `DO NOT AUTHORIZE REBALANCE`. Four mandate requirements remain unverified, and the generative-AI evidence-review workflow is approved only for limited evidence review—not for autonomous financial decision-making or implementation.

## Financial Mandate and Decision Date

The modeled mandate is a **$50 million scholarship endowment** with a **ten-year investment horizon**, a **$2 million annual scholarship requirement**, a **6% annual net return objective**, and a **minimum 4% reserve allocation**. The financial decision date is October 16, 2026. The December 2026 model execution, documentation, AI review, and hypothetical-scenario records are project chronology; they are not financial-market inputs for the October decision date.

## Corporate and Investment Integration

The shared verified input is the 10-year Treasury Constant Maturity Rate (`DGS10`). Its observation date is October 15, 2026; its ALFRED vintage date and financial decision date are October 16, 2026. The preserved verified rate is **5.10%**, above the **5.00%** governance threshold. The source is available with a date-level limitation: the graph export establishes availability in the selected daily vintage but does not establish an intraday release time. It therefore cannot support intraday timing conclusions. See the [verified DGS10 snapshot](../data/dgs10_snapshots/dgs10_2026-10-16_evidence.json).

ADM uses DGS10 as the nominal CAPM risk-free-rate proxy. That update affects cost of equity, WACC, and DCF valuation. The endowment instead compares DGS10 with the governance threshold to decide whether committee review is required; it does not use DGS10 as a replacement for historical ETF return estimates. ADM is a corporate valuation and does not represent the endowment ETF holdings, prove their suitability, or determine their allocation weights.

## Corporate Finance Results

| Measure | Original ADM assumption | Integrated verified baseline |
|---|---:|---:|
| Risk-free rate | 4.75% | 5.10% |
| Cost of equity | 7.2754% | 7.6254% |
| WACC | 6.6894% | 6.9779% |
| Enterprise value | $7,299.90 million | $6,810.28 million |
| Residual equity value per share | -$0.7409 | -$1.7567 |

The integrated rate change is a partial update, not a complete refresh of all corporate assumptions. Beta, equity-risk premium, assumed cost of debt, operating assumptions, terminal-growth assumption, and other underlying inputs remain the retained ADM model inputs. Negative residual equity value is a modeled enterprise-to-equity bridge result; it is not a literal negative stock price.

All six financial-statement and financing validation checks pass: balance-sheet balance, cash reconciliation, minimum-cash maintenance, liquidity-facility limit, retained-earnings roll-forward, and debt roll-forward. Passing checks do not eliminate financing risk. In particular, facility headroom declines from approximately **$5,289.49 million in 2026** to **$855.77 million in 2030**. The DCF remains sensitive to its operating assumptions, discount rate, terminal-growth assumption, and terminal-value contribution. The deterministic results are in the [committed baseline](../outputs/phase2_baseline.json).

## Endowment Investment Results

| ETF | Weight | Dollar allocation |
|---|---:|---:|
| BIL | 70% | $35 million |
| VTI | 20% | $10 million |
| VXUS | 10% | $5 million |
| IEF | 0% | $0 |
| AGG | 0% | $0 |

The retained portfolio has a modeled gross annual return of **6.1547%**, modeled net annual return of **6.0547%**, modeled annualized volatility of **4.5804%**, and a **10-basis-point** planning implementation-cost assumption. The net-return cushion above the 6% objective is approximately **5.47 basis points**. Its reserve allocation is 70%. BIL is a Treasury-bill ETF, not literal cash. These are modeled historical expected-return results, not guarantees of future returns.

This annualized historical return and volatility analysis does not independently establish ten-year scholarship-spending sustainability. The stated $50 million endowment, $2 million annual scholarship requirement, and ten-year horizon remain planning constraints rather than a completed spending-sustainability simulation.

## Mandate Compliance and Governance

The deterministic review reports **seven passed checks, four unverified checks, and zero failed checks**. The passed checks cover weights totaling 100%, no borrowing or short selling, the reserve requirement, the planning ETF cap, the net-return objective, no direct derivatives, and fund expense-ratio evidence.

The following requirements remain unverified and therefore prevent treating the plan as fully compliant:

1. Portfolio-level five-day liquidity of at least 85%.
2. Aggregate single-company issuer exposure of no more than 10%.
3. Underlying-fund derivatives compliance.
4. Annual rebalancing and turnover assessment against the 25% threshold, which requires a prior approved allocation.

The verified DGS10 value produces `COMMITTEE REVIEW REQUIRED`; the deterministic implementation state is `DO NOT AUTHORIZE REBALANCE`. Zero failed checks does not establish full compliance when required evidence is still unverified.

## Locked Changed-Input Experiment

The [Locked Changed-Input Record](locked-changed-input-record.md) preserves an independent prediction committed before execution in [`7f218ebb766c3966087d1871b6e4dd37507fd7dd`](https://github.com/bstroble04/Capstone/commit/7f218ebb766c3966087d1871b6e4dd37507fd7dd). The executed evidence is [locked_changed_input_dgs10_20261208T192624Z.json](../outputs/locked_changed_input_dgs10_20261208T192624Z.json).

The experiment hypothetically reduced DGS10 from 5.10% to 4.75%, without changing verified historical evidence or any other financial assumption. ADM WACC decreased to approximately 6.6894%, and ADM enterprise value increased by approximately $489.62 million. Endowment modeled returns, volatility, and allocation were unchanged. Hypothetical governance became `ELIGIBLE FOR COMMITTEE REVIEW`, while actual financial implementation remained unauthorized. The original prediction incorrectly identified three rather than four unverified mandate requirements. This sensitivity does not replace verified historical evidence, provide a new ALFRED observation, or authorize financial implementation.

## Cross-Component Failure Test

The actual regression test [`test_missing_vintage_withholds_corporate_and_endowment_authorization`](../tests/test_integration.py) supplies an explicitly labeled fixture with no eligible pre-decision DGS10 observation. It verifies that missing verified shared-rate evidence withholds ADM's rate-dependent valuation and sets the endowment authorization to `DO NOT AUTHORIZE REBALANCE`. The test demonstrates the shared evidence dependency and prevents a missing vintage from being silently substituted or treated as valid.

## Generative AI Contribution and Human Review

The load-bearing generative-AI workflow creates a structured qualitative evidence review from the deterministic evidence packet through [`committee_review.py`](../src/ai/committee_review.py), then applies the deterministic [`output_guard.py`](../src/ai/output_guard.py). Generative AI contributed qualitative evidence assessment, tensions, risks, missing-evidence discussion, and conditions; it did not calculate or authorize the financial decision.

Three actual live AI responses were obtained and rejected by the applicable safeguards: [baseline review](../outputs/ai_review/baseline_review_20261203T154913Z.json), [revised review](../outputs/ai_review/revised_review_20261208T161215Z.json), and [final review](../outputs/ai_review/final_review_20261208T162747Z.json). The live responses included contradictory or unsupported reasoning, including confusion between ADM's valuation update and the endowment governance threshold. Human challenge, guard refinements, and transparent documented corrections were necessary. The [finalized corrected AI evidence review](../outputs/ai_review/finalized_correction_20261208T190042Z.json) was approved only for limited evidence-review use. It is not an unmodified live response; neither its limited approval nor any AI result authorizes financial implementation or approves the entire system. See [AI validation and use](validation-and-ai-use.md) for the complete artifact and review history.

## Final Student Recommendations

### Financial action — DEFER FINANCIAL IMPLEMENTATION

The committee should defer financial implementation for now while keeping the proposed fund mix on the table for further review. Even though the plan meets the 6% net return goal, maintains a large reserve allocation, and has relatively low modeled volatility, the expected return only exceeds the target by approximately 0.055 percentage points. That leaves very little room for error if the market shifts, especially since past returns do not guarantee future results. On top of that, four important compliance requirements remain unverified, and the verified Treasury rate is above the governance threshold. Additionally, ADM’s company valuation cannot be used as a shortcut to prove that the ETF portfolio is safe. Deferring implementation allows us to recognize the benefits of the plan without initiating a trade before all the necessary safeguards are satisfied.

### System-use disposition — REVISE FOR LIMITED HUMAN-SUPERVISED ANALYTICAL USE

The committee should vote to revise the financial system while still allowing limited analytical use under human supervision. The tool successfully connects corporate and investment finance, passed all 48 automated tests, and behaved consistently when we changed the interest rate. It also successfully prevented unauthorized implementation when evidence was missing and kept verified historical evidence separate from hypothetical scenarios. However, the AI component sometimes provided contradictory reasoning and required human oversight and safeguards to correct its mistakes. Because four mandate checks remain unverified and the AI is not foolproof, the system is helpful for exploring financial data but should not be trusted to make final decisions independently.

The reference to 48 tests is preserved as the test count available when the student wrote this recommendation. Phase 5 subsequently added a recommendation-control regression. After the Phase 5B validation run, the full suite passed with **49 tests**.

Subsequent Phase 6 validation, including clean-environment and Streamlit rendering coverage, passed with **53 tests**. See the [cold-run validation record](cold-run-validation.md). This later result does not change the student's historical 48-test statement or the Phase 5B 49-test record.

## Conditions, Limitations, and Reversal Triggers

### Before reconsidering financial implementation

The committee should require source-backed verification of all four outstanding mandate requirements, completion of the required committee review, confirmation that the return objective and all other mandate requirements remain satisfied, and updated evidence appropriate to the actual implementation date. The limited return cushion and the date-level rather than intraday DGS10 evidence limitation should remain explicit in that review.

### Before reconsidering broader system approval

The committee should require independent cold-run testing, resolution of material financial and AI-reasoning issues, continued passing deterministic and cross-component validations, and effective human oversight and evidence safeguards. Independent cold-run testing has **not** occurred in this phase.

### Student reversal triggers

I would reconsider my recommendation and support approving the plan if we verify the four missing compliance requirements—five-day liquidity, single-issuer limits, underlying derivatives, and portfolio turnover—and complete the required committee review triggered by the Treasury rate. Independent testing confirming that someone else can successfully run the system, along with addressing the AI's contradictory reasoning, would also make me more comfortable approving the system itself. On the other hand, I would shift my recommendation toward rejecting the proposal if updated calculations show the net return dropping below the 6% target or if any mandate requirement fails. Finally, if the system continues making unsupported financial claims after revisions, I would recommend rejecting the tool altogether.

## Supporting Evidence

- [Committed deterministic baseline](../outputs/phase2_baseline.json)
- [Verified DGS10 source snapshot](../data/dgs10_snapshots/dgs10_2026-10-16_evidence.json)
- [Locked Changed-Input Record](locked-changed-input-record.md)
- [Executed changed-input artifact](../outputs/locked_changed_input_dgs10_20261208T192624Z.json)
- [Integration and cross-component tests](../tests/test_integration.py)
- [AI validation documentation](validation-and-ai-use.md)
- [Original live AI response](../outputs/ai_review/baseline_review_20261203T154913Z.json)
- [Revised live AI response](../outputs/ai_review/revised_review_20261208T161215Z.json)
- [Final live AI response](../outputs/ai_review/final_review_20261208T162747Z.json)
- [Finalized corrected AI evidence review](../outputs/ai_review/finalized_correction_20261208T190042Z.json)
- [AI evidence-review workflow](../src/ai/committee_review.py)
- [AI output guard](../src/ai/output_guard.py)
