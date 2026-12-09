# Video 2 Transcript — Technical Overview

- **Student:** Brianna Stroble
- **Course:** FIN 43900 — Fall 2026
- **Institution:** Purdue University
- **Recording date:** December 9, 2026
- **YouTube:** https://youtu.be/tqOSM4q6nLg
- **Original Teams recording duration:** 10 minutes, 55 seconds

**Transcription editing disclosure:** This transcript was generated from the original Microsoft Teams recording and lightly edited with AI assistance to correct automated transcription errors, spelling, punctuation, capitalization, and financial terminology. The original presentation content and sequence have been preserved. Substantive factual clarifications are identified separately.

## Transcript

**Brianna Jane Stroble — 0:16**

Hi, my name is Brianna Stroble, and this video provides a technical overview of my FIN 43900 Capstone. I use ChatGPT and Codex to assist with development, testing, documentation, and evidence review, and Purdue GenAI Studio for the application's generated AI component. Original AI responses and human-approved corrections are documented separately. The financial analysis and decisions are my own, and this project is for educational purposes only and is not investment advice.

My system is a Python-based web application built using Streamlit. The README provides instructions for cloning the repository, installing the required dependencies, starting the application, and running the automated tests. The application can be launched using the command shown here.

The main entry point is `app.py`, which loads the committed financial baseline and organizes the results into six tabs: Shared Rate Evidence, ADM Valuation, Endowment, AI Evidence Review, Committee Decision, and Locked Experiment. A user can reproduce the deterministic financial results and access the approved preserved AI evidence review without needing my personal API credentials.

The corporate finance component comes from my first project, which focused on ADM's financial statements, operating assumptions, and discounted cash flow valuation. The investment component comes from my second project, which focused on historical ETF performance, portfolio optimization, mandate compliance, and Treasury-rate governance. It preserves the original financial methodologies and adds integration functions that allow the two components to communicate.

The primary shared input is DGS10, which represents the 10-year Treasury Constant Maturity Rate. Although both components use the input, the system maintains separate financial decision rules for the components.

This system uses October 16, 2026, as its financial decision date. The DGS10 evidence comes from ALFRED, which allows me to use a historical data vintage rather than simply relying on the latest available observation. The selected observation is October 15, 2026, with a value of 5.10%, using the October 16 vintage.

The application verifies the committed CSV using a SHA-256 hash and reconstructs the selected observation date, value, vintage cutoff, units, and governance result. The hash verification allows for documented Windows and other operating-system line-ending differences, but it does not allow changes to the underlying financial data. If the evidence is missing, altered, or inconsistent, the application quarantines it rather than silently using unsupported data. This verification establishes consistency with the committed evidence. It does not independently authenticate ALFRED itself or establish the exact intraday availability of the observation.

The ADM rate adapter takes the verified DGS10 observation and passes it into the original corporate finance model. One important repair was ensuring that changing the risk-free rate actually recalculates the cost of equity rather than continuing to use a previously stored value. The cost of equity is calculated using CAPM, which combines the risk-free rate with beta multiplied by the equity risk premium. The original ADM model uses a risk-free rate of 4.75%. Updating that rate to 5.10% increases the cost of equity from approximately 7.28% to 6.63%.

> **Editorial clarification — verified model result:** The automated transcript reports “6.63%.” The verified model result is **7.6254%** (approximately **7.63%**), increasing from **7.2754%** (approximately **7.28%**). The audio was not independently re-verified, so the reported spoken number is retained above rather than silently replaced.

The updated cost of equity is then incorporated into WACC, increasing it from approximately 6.69% to 6.98%. Using the higher discount rate reduces enterprise value from approximately $7.3 billion to $6.81 billion. Other operating assumptions remain unchanged, so this represents a partial rate update rather than a complete refresh to ADM's valuation.

The corporate model also performs financial-statement reconciliation and financing checks. The integration engine connects the two components using the same verified Treasury-rate record. For ADM, the rate affects the cost of equity, WACC, and discounted cash flow rate. For the endowment, the rate is compared against a 5% governance threshold. Since the verified rate is 5.10%, the endowment requires committee review. It is important to recognize that ADM's enterprise value does not determine the endowment's ETF allocation. The integration occurs through the shared financial input, not through treating ADM as representative of the portfolio.

The investment engine uses 60 months of historical monthly ETF returns to estimate expected returns, volatility, and portfolio relationships. The investment universe includes BIL, IEF, AGG, VTI, and VXUS. The system evaluates constrained allocations against the endowment's return objective and investment requirements.

The resulting allocation is 70% BIL, 20% VTI, and 10% VXUS. After incorporating the 10-basis-point planning implementation cost, the modeled net return is approximately 6.0547%, with annualized volatility of approximately 4.58%. Although the modeled return exceeds the 6% objective, it only does so by approximately 5.47 basis points. The system also distinguishes between passed, failed, and unverified mandate requirements. Missing evidence is not treated as a successful compliance check.

The generative AI component begins by constructing an evidence packet from the deterministic financial results. The generative committee-review function sends a structured prompt to Purdue GenAI Studio asking the model to identify qualitative tensions, missing evidence, limitations, and decision conditions. This is different from the deterministic financial calculations because the AI is reviewing relationships and reasoning across multiple pieces of evidence.

The response is then processed by the output guard, which checks its structure, evidence references, numerical claims, compliance classifications, required limitations, and potentially unauthorized financial language. All three original live responses were rejected, and the original responses were preserved for transparency. The finalized human-corrected response passed the guard and was approved only for limited evidence review. The AI cannot override the deterministic financial restrictions or make the final investment decision.

The application also validates previously saved AI artifacts before allowing them to establish active evidence-review readiness. It checks whether the artifact matches the current financial baseline, verifies its source lineage, confirms its approval status, and runs the output guard again.

Another important control clears previous approval information when a new response is requested or manually validated. This prevents a rejected response from accidentally inheriting the approval status of an earlier accepted response. A limited AI evidence-review approval remains separate from overall committee readiness and financial implementation authorization.

To test this integrated system, I independently wrote a prediction without AI assistance and committed it to GitHub before executing the experiment. I selected a hypothetical decrease in DGS10 from 5.10% to 4.75%. I predicted that ADM's cost of equity and WACC would decrease, causing enterprise value to increase, while the endowment's historical return estimates and allocation would remain unchanged.

The experiment produced the expected financial effects. ADM's WACC decreased to approximately 6.69%, and enterprise value increased by approximately $489.62 million. The endowment's allocation, modeled returns, and volatility remained unchanged. The hypothetical governance status changed to eligible for committee review, but implementation remained unauthorized. My reflection also identified two areas where my prediction needed refinement. There were four unverified mandate checks rather than three, and the Treasury-rate change directly affected the cost of equity rather than the cost of debt. The original prediction was preserved without being rewritten after the experiment.

I also tested what happens when the shared Treasury-rate evidence cannot be verified. The cross-component failure test confirms that missing-vintage evidence causes the system to withhold ADM's rate-dependent valuation while preventing endowment implementation authorization. Additional tests evaluate altered data, missing snapshots, and newline normalization.

I also tested AI artifact validation and stale approval prevention. These tests are important because they demonstrate how the system responds when an input fails rather than only confirming that it works under ideal conditions.

Finally, I completed cold-run testing to evaluate whether the system could be reproduced from a clean repository. During additional application testing, I identified a runtime error involving the way financing-headroom years were referenced. That error was corrected and documented, and a Streamlit application-rendering test was added. The final automated test suite contains 59 passing tests, including application rendering and financial validation. Overall, the system integrates the two previous projects, reproduces the financial results, documents its assumptions, and includes controls that prevent unsupported evidence from being treated as a valid financial plan or decision. Thank you.
