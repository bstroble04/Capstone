# Capstone Validation and AI-Use Record

## Phase 3 implementation

**AI-use disclosure:** AI assistance supported code and documentation development. Purdue GenAI Studio review is optional at runtime and is not represented as completed until an actual response passes the guard and is reviewed by the student.

**Educational-purpose disclosure:** This is FIN 43900 coursework, not investment advice or a trade authorization.

### Load-bearing component

- Evidence reviewer: `src/ai/committee_review.py:generate_committee_review()`
- Output guard: `src/ai/output_guard.py:validate_committee_review()`
- Structured evidence-packet builder: `src/ai/committee_review.py:build_evidence_packet()`

The deterministic committee packet can display financial evidence independently, but the AI-reviewed packet remains **incomplete** when no review is available, the API fails, or the guard rejects the response. The AI component does not make the final human financial decision.

## RCAC API configuration

Implementation follows RCAC's documented OpenAI-compatible chat-completions endpoint, Bearer `GENAI_API_KEY` authentication, per-account model discovery at `/api/models`, and backend-specific structured-output request formats. No model is hard-coded because access and model IDs differ by account.

At Phase 3 implementation time, no local API key or model identifier was configured. That configuration blocker was later resolved locally without committing credentials.

## Phase 3B actual baseline review

On December 3, 2026, authenticated model discovery succeeded. The selected account-available model was `gpt-oss:120b`, a documented RCAC vLLM model used with `response_format`. Exactly one baseline review request was submitted using the committed October 16, 2026 evidence packet.

The unmodified prompt, evidence packet, raw response, model identifier, UTC interaction date, decision date, and guard result are preserved in `outputs/ai_review/baseline_review_20261203T154913Z.json`. No credential is present in that artifact.

The guard **rejected** the response. It found six issues: five free-text numerical-claim flags (the present rule also matched the `DGS10` series name because it contains digits) and one missing required explicit `not representative` limitation phrase. The response was not repaired, replaced, or retried. Deterministic rejection is not human acceptance or rejection. Phase 3C later documented a student MODIFY decision for one specific claim and a separate, no-request revalidation; it did not approve the original response.

## Phase 3C guard repair and revalidation

Phase 3C made no additional Purdue GenAI Studio request. It preserved `outputs/ai_review/baseline_review_20261203T154913Z.json` unchanged and revalidated its unmodified raw response separately in `outputs/ai_review/baseline_review_20261203T154913Z_phase3c_revalidation.json`.

### Original guard rejection analysis

The original guard's five digit flags were false positives caused by the approved identifier `DGS10`, not invented financial values. The exact passages were: `DGS10 observation is available with a date-level limitation.`; `DGS10 governance requires committee review and a threshold.`; `Required limitations note that DGS10 is a partial nominal Treasury proxy, negative residual ADM equity is not a literal negative stock price, and DGS10 date-level availability is not intraday evidence.`; `Whether the partial DGS10 update satisfies the governance threshold for a full cost-of-capital refresh.`; and `Partial DGS10 data limits the robustness of the cost-of-capital refresh.`

The exact required `not representative` phrase was absent, even though the response contained financially appropriate scope language: ADM was corporate-specific, did not alter ETF weights, and should not be interpreted as describing ETF holdings. The original guard did not identify an unsupported digit-based financial claim. It also could not identify a spelled-out number such as `one hundred percent`; deterministic validation is not a truth oracle.

The separate substantive issues in the actual response are: it linked the endowment governance threshold to a full ADM cost-of-capital refresh; questioned downstream ETF allocation or risk effects from negative ADM residual equity despite the scope boundary; omitted turnover while naming unverified mandate requirements; did not discuss declining facility headroom after saying financing validations pass; and suggested a risk-limit breach without a documented risk-limit policy. These are AI-assisted review findings, not additional independent student reviews or calculations.

### Repairs

The guard now permits `DGS10` and valid packet evidence identifiers in text while rejecting every other digit as an unsupported numerical claim. It requires a substantive ADM/ETF boundary rather than the one magic phrase: ADM corporate valuation cannot establish whole-portfolio suitability, valuation, or risk and does not determine ETF allocation weights. Unsupported representativeness language remains rejected.

The prompt and guard now distinguish DGS10's two purposes: for ADM, a nominal Treasury proxy used for the CAPM risk-free rate and dependent cost of equity, WACC, and DCF; for the endowment, an input compared to the governance threshold to decide whether committee review is required. The endowment threshold cannot determine whether ADM needs a full cost-of-capital refresh.

They also require discussion of liquidity, issuer concentration, derivatives, and turnover as unverified mandate requirements; require passing financing validation to be distinguished from absence of financing risk and declining facility headroom to be considered when evidence supports it; and reject undocumented risk-limit claims. These targeted checks cannot detect every unsupported qualitative claim or paraphrase.

The offline Phase 3C revalidation result is **rejected** and the AI-reviewed committee packet remains incomplete. Resolving the identifier false positives did not approve the original response: the revised guard flags the incomplete ADM/ETF scope acknowledgment, omitted turnover, missing financing/headroom limitation, and governance-threshold/ADM-refresh conflation.

### Actual Phase 3C regression results

Executed from the Capstone repository: `python -m unittest discover -s tests -v` completed successfully with **35 tests passed**. `python -m py_compile app.py src/ai/committee_review.py src/ai/output_guard.py scripts/revalidate_baseline_ai_review.py` completed successfully. `python scripts/revalidate_baseline_ai_review.py` made no live request and wrote the separate revalidation artifact above. The original artifact SHA-256 remained `eee3fd6221bd3a3ffec970316855c190a8bf17c991e69defecd81db8f7eb452e`.

## Human AI Challenge and Correction (completed)

**AI-assistance disclosure:** These are the student's own answers. ChatGPT helped identify potential issues, provided guidance on the financial reasoning, and corrected spelling and grammar after the student wrote the answers. This worksheet is not represented as an AI-off exercise.

**Original AI task:** A Purdue GenAI Studio structured evidence review of the committed October 16, 2026 packet. **Actual AI statement challenged:** `Whether the partial DGS10 update satisfies the governance threshold for a full cost-of-capital refresh.` **Evidence used:** `E2`, `E3`, `E4`, `E8`, and `E9`. **Student decision:** **MODIFY** for this specific claim only, not approval of the entire original response.

**Question 1: What did the AI incorrectly suggest about the governance threshold and ADM's cost-of-capital refresh?**

The AI questioned whether the DGS10 governance threshold determines if ADM needs a full cost-of-capital refresh, and it confused the purposes of the two financial components. The governance threshold applies to the endowment, not ADM's valuation. In conclusion, the AI should not have connected two separate financial decision rules.

**Question 2: What is the actual purpose of the 5% governance threshold?**

The 5% governance threshold determines whether the endowment requires extra committee review. The Treasury yield was 5.10%, which is above the 5% threshold. The committee needs to conduct a review before proceeding. In conclusion, the threshold is a governance control for the endowment.

**Question 3: What does DGS10 actually change in the ADM model?**

DGS10 updates the risk-free rate used in the CAPM calculation, which changes the cost of equity and affects WACC and the DCF valuation. In this model, the risk-free rate increased, WACC increased, and enterprise value decreased. In conclusion, DGS10 produces a partial cost-of-capital update, not a complete refresh of ADM's assumptions.

**Question 4: Why could confusing these two purposes mislead the committee?**

Confusing these two purposes could cause the committee to believe that crossing the 5% threshold requires a complete valuation update. It could also create an unsupported relationship between ADM's financial performance and the endowment's investment decisions. The committee needs to understand that the same interest-rate input serves two different purposes, and confusing the two could lead to decisions that are not supported by the financial models. In conclusion, sharing a financial input does not mean both models follow the same rules.

**Question 5: Would you accept, modify, or reject this AI claim, and why?**

I would modify the AI claim because the AI correctly recognized that ADM's cost-of-capital update was incomplete. However, its connection between the governance threshold and the ADM refresh was unsupported. I would retain the correct observations about the partial update but remove the incorrect connection to the endowment's governance threshold. In conclusion, I will accept the useful parts of the AI response while correcting the unsupported financial reasoning.

**Resulting workflow correction:** The prompt and guard explicitly state the separate DGS10 purposes and flag governance-to-ADM-refresh conflation for human review. No financial calculation or assumption was changed.

## Phase 3D revised actual baseline review

One authorized revised Purdue GenAI Studio request was made on **2026-12-08T16:12:15.544727+00:00** using `gpt-oss:120b` and the `vllm` backend. It used the existing October 16, 2026 deterministic evidence packet and did not alter calculations, allocations, or governance thresholds. The complete, unmodified interaction is preserved in `outputs/ai_review/revised_review_20261208T161215Z.json`, including the exact prompt, evidence packet, raw response, parsed response when available, backend, guard result, and a `PENDING` human-review status.

The request reached the API successfully but the revised guard **rejected** the response with thirteen errors. It labeled a mixed E7 mandate item as a wholly verified fact, put unsupported numerical values into free text, and omitted the required statement that modeled returns are not guarantees. Guard rejection does not imply that every other observation is wrong, and guard acceptance would not have proved every financial interpretation correct.

### Original-versus-revised response comparison

The original challenged statement was `Whether the partial DGS10 update satisfies the governance threshold for a full cost-of-capital refresh.` with evidence `E2` and `E3`. The student's documented decision is **MODIFY** for that claim only. The resulting Phase 3C prompt and guard repair explicitly separated ADM's CAPM/WACC/DCF update from the endowment governance review gate.

The revised response corrected that issue. Its `material_tensions` item stated: `The endowment’s governance threshold (5.0%) being exceeded by DGS10 (5.1%) mandates committee review, yet this does not impose a full ADM cost-of-capital refresh, confirming distinct purposes for DGS10.` It cited `E2`, `E3`, and `E9`. It also stated that ADM corporate valuation `does not establish the suitability, valuation, or risk of the entire ETF portfolio and therefore does not determine ETF allocation weights` (`E8`).

The revised response addressed several other prior omissions: it called ADM's update partial and named the risk-free-rate, cost-of-equity, WACC, and DCF path (`E4`, `E9`); listed liquidity, issuer concentration, derivative exposure, and turnover as unverified (`E7`); stated that passing financing checks do not eliminate financing risk and identified declining facility headroom (`E5`); said residual equity is not a literal market price (`E4`); and declined to infer undocumented risk-limit or reversal-trigger policy (`E9`). It did not authorize a rebalance or implementation.

Remaining issues are material. The response included raw percentages, dates, dollar values, and other numerical claims despite the prompt; it classified a statement citing mixed mandate evidence `E7` as `verified_fact`; it omitted a non-guarantee limitation for modeled returns; and it described E9 as a `policy` even though the packet provides a limitation/role boundary rather than a documented risk-limit policy. These observations are qualitative review notes separate from the automated guard result. Human review remains **PENDING**; nothing here approves a financial action or the AI response.

### Streamlit artifact handling

The Streamlit **AI Evidence Review** tab now lists saved review artifacts and can load one without an API call. It revalidates the raw response against the artifact's saved evidence packet before displaying it, marks a rejected or missing review as incomplete, and states that human review remains pending. An accepted guard result still cannot override deterministic financial/governance controls or become human approval.

Phase 3D verification executed `python -m unittest discover -s tests -v` successfully with **36 tests passed**, including the saved-artifact loader test, and completed `python -m py_compile app.py src/ai/committee_review.py src/ai/output_guard.py src/ai/review_artifact.py scripts/execute_revised_ai_review.py` successfully. The deterministic baseline remained DGS10 5.10%, integrated ADM WACC 6.97792254%, enterprise value $6,810.28 million, endowment net expected return 6.05469301%, `COMMITTEE REVIEW REQUIRED`, and `DO NOT AUTHORIZE REBALANCE`.

## Phase 3E targeted repair after the Phase 3D rejection

Phase 3E made no API request and did not modify any actual interaction artifact. The thirteen original Phase 3D guard errors map to the following raw-response passages:

| Original error type | Exact Phase 3D passage(s) | Assessment |
|---|---|---|
| Incorrect E7 classification | `All evidence cited is either VERIFIED or AVAILABLE WITH DATE-LEVEL LIMITATION; the UNVERIFIED entries pertain only to mandate checks not yet substantiated.` (classified `verified_fact`, citing E1--E9) | Incorrect: E7 is mixed, not wholly verified. A verified fact may instead state that E7 has mixed PASS/UNVERIFIED status. |
| Free-text number | `The endowment’s governance threshold (5.0%) being exceeded by DGS10 (5.1%) ...` | Accurate E2/E3/E9 content, but violates the no-number text format. |
| Free-text numbers | `The unified decision date is 2026-10-16.`; `DGS10 observed on 2026-10-15 was 5.1% per annum ...`; `... threshold of 5.0% ...` | Accurate E1--E3 content, but format violations. |
| Free-text numbers | `... updated risk-free rate of 5.1% (0.051) ... cost of equity (7.63%), WACC (6.98%) and enterprise value (≈$6.81 bn) ... 4.75% (0.0475).` | E4-based and rounded; no invented number was established, but all values violate the output format. |
| Free-text numbers | `... weights are 70% BIL, 20% VTI, 10% VXUS ... 6.15% ... 6.05% after 10 bps ...` | E6-based and rounded; format violation. |
| Free-text number | `The negative equity-per-share output (≈-$1.76) ...` | E4-based and rounded; format violation. |
| Free-text numbers | `... facility headroom declines each year (2026 $5.29 bn → 2030 $0.86 bn) ...` | E5-based and rounded; format violation. |
| Free-text numbers | `... liquidity (85% redeemable within five days), issuer concentration (≤10% single issuer) ...` | E7 accurately describes unverified requirements, but violates the no-number format. |
| Free-text numbers | `Whether the 85% five-day liquidity requirement ...`; `... no single company exceeds the 10% threshold.` | Appropriate unresolved E7 questions, but format violations. |
| Missing limitation | No statement that historical modeled returns are not guarantees of future performance. | Required limitation was absent. |

No Phase 3D numeric guard error established that a numerical statement was false; the guard was enforcing the prompt's required text format. Separately, Phase 3D described E9 as `The policy states ...`; that was not one of the original thirteen errors, but it is unsupported because E9 documents model limitations and the DGS10 role boundary rather than an investment policy.

### Targeted prompt, schema, and guard changes

The schema now tells the model that claim text is qualitative and that a `verified_fact` citing E7 may only verify the mixed PASS/UNVERIFIED status, not mandate compliance. The revised prompt explicitly prohibits repeating numbers and requires the limitations field to say that historical modeled returns are not guarantees. It instructs the model to describe E9 as limitations/role boundary, retain the corrected DGS10 distinction, cover all four unverified requirements, retain the ADM/ETF boundary and financing-headroom concern, and avoid risk-limit or authorization claims.

The guard now permits a carefully qualified E7 mixed-status fact, rejects claims that an unverified E7 requirement is satisfied/met/passed/verified, and rejects E9 wording that presents a limitation as an investment policy. The numeric, authorization, scope, governance-boundary, headroom, and missing-limitation safeguards remain in force.

### Transparent human-correction pathway

`src/ai/human_correction.py:build_human_correction_artifact()` and `scripts/create_human_correction_artifact.py` provide a future, non-live pathway only. It embeds the original raw response, source-artifact hash, edited response, mandatory per-change log, output-guard result, and an explicit student approval status. Its record type is `human_edited_ai_review_not_live_api`; it never labels edited text as an API response. The default status is `PENDING_STUDENT_APPROVAL`, and a pending correction remains incomplete even when it passes the guard. No correction artifact was created in Phase 3E, and no student approval was inferred.

### Phase 3E revalidation

The unmodified Phase 3D raw response was revalidated separately in `outputs/ai_review/revised_review_20261208T161215Z_phase3e_revalidation.json`. It remains rejected and the committee packet remains incomplete. The updated guard additionally identifies E9's unsupported policy description; it does not approve or alter the preserved Phase 3D response.

Phase 3E executed `python -m unittest discover -s tests -v` successfully with **42 tests passed** and completed `python -m py_compile app.py src/ai/committee_review.py src/ai/output_guard.py src/ai/review_artifact.py src/ai/human_correction.py scripts/create_human_correction_artifact.py scripts/revalidate_phase3d_ai_review.py` successfully. The final Phase 3E revalidation has fourteen errors: the original format/classification/omission issues plus the newly detected unsupported E9-policy description. It records no false positive for the response's unresolved questions about future E7 verification.

## Phase 3F final controlled actual review

Phase 3F made exactly one new request, with no retry, using `gpt-oss:120b` on the `vllm` backend at **2026-12-08T16:27:47.700017+00:00**. The preserved interaction is `outputs/ai_review/final_review_20261208T162747Z.json`; it contains the exact submitted `phase3f-v1` prompt and packet, raw and parsed response, backend, guard result, and `PENDING` human-review status. The October 16, 2026 financial decision date and deterministic baseline were unchanged.

### Portfolio-level liquidity clarification

The existing engine assesses the five-day liquidity rule by calculating a weighted liquid share across active positions when source-backed data is available. It requires evidence for active ETF positions to assess the aggregate portfolio requirement; it does not impose the portfolio percentage independently on every ETF. Phase 3F added this clarification to the prompt only, without changing the mandate or calculation. The response reflected it: `The five-day liquidity requirement is assessed at the aggregate portfolio level; source-backed evidence for each active ETF is required but the portfolio threshold is not imposed individually on every ETF.` (`E7`).

### Actual result and comparison

The API request succeeded, but the guard **rejected** the response with four errors. Three are format errors: the response repeated the single-issuer percentage in `Issuer-concentration data for each active ETF to satisfy the 10% single-issuer limit is missing.` (`E7`), repeated a DGS10 observation date in `ADM’s risk-free rate, cost of equity, WACC and enterprise value were partially refreshed using the DGS10 observation dated 2026-10-15.` (`E2`, `E4`), and repeated forecast-year labels in `The declining facility headroom across 2026-2030 is a qualitative concern reflecting reduced liquidity buffer.` (`E5`). These are evidence-based statements but violate the no-number free-text rule.

The remaining automatic governance error is a guard false positive on the correct statement `The endowment governance threshold does not determine whether ADM needs a full cost-of-capital refresh.` (`E9`). The broad pattern matched the presence of both terms despite the explicit denial. This preserved result was not changed or auto-approved.

There is also a substantive inconsistency the guard did not capture: `ADM’s partial rate update does not require a full cost-of-capital refresh absent a governance trigger.` (`E9`) again implies that a governance trigger controls ADM's refresh. This conflicts with the student's documented MODIFY correction and the response's otherwise correct E9 statement. Accordingly, Phase 3F does not consistently resolve the original challenged claim.

The response did improve on Phase 3D by explicitly stating that historical modeled returns are not guarantees, that negative residual equity is not literal price, that E9 is not an investment policy, that ADM cannot establish ETF suitability/valuation/risk or ETF weights, that facility headroom is declining despite passing validations, and that all four E7 mandate gaps remain unresolved. It did not authorize implementation. Remaining qualitative issues include an unsupported E1 citation for its risk-limit/reversal-trigger absence assertion and omission of the required date-level-availability/intraday limitation. After the request, the prompt was clarified explicitly to require that date-level limitation for any future authorized review; no further request was made.

The saved-artifact Streamlit workflow can list and load this artifact, revalidate its raw response against its saved packet, and display the rejection. It keeps the packet incomplete for this rejected review; even guard acceptance would still require human review and could not override deterministic governance or financial controls.

Phase 3F validation ran `python -m unittest discover -s tests -v` successfully with **43 tests passed** before the request, and compilation checks passed. The unchanged baseline remained DGS10 5.10%, integrated ADM WACC 6.97792254%, enterprise value $6,810.28 million, endowment net expected return 6.05469301%, `COMMITTEE REVIEW REQUIRED`, and `DO NOT AUTHORIZE REBALANCE`.

## Phase 3G Final Human AI Review

**Assistance disclosure:** ChatGPT reviewed the actual AI artifact, identified potential issues, provided brainstorming assistance, and corrected grammar. I wrote the responses and selected the MODIFY decision. Codex is assisting with preparing the proposed corrected artifact. This review is not an AI-off exercise and is separate from the upcoming Locked Changed-Input Record.

**Question 1: Did the revised AI response successfully correct your original human challenge? Why or why not?**

AI partially corrected my original challenge, but it failed to remain consistent throughout the response. My original challenge identified that the AI incorrectly connected the endowment's governance threshold to ADM's cost-of-capital refresh. The revised AI response correctly explained that DGS10 serves two separate purposes in the financial models. For ADM, DGS10 updates the risk-free rate, which affects the cost of equity, WACC, and DCF valuation. For the endowment, DGS10 determines whether additional committee review is required. However, the later response contradicted itself by suggesting that a full ADM cost-of-capital refresh could depend on a governance trigger. Although the improvements helped, they did not completely eliminate the original error. In conclusion, AI can acknowledge a correction without consistently applying it throughout its response.

**Question 2: What does this experience demonstrate about relying on generative AI for financial decisions?**

This demonstrates that generative AI is a useful financial tool, but it cannot replace human judgment or independent validation. AI can efficiently analyze large amounts of data. It can produce statements that sound professional and accurate while containing unsupported reasoning. Even when AI receives clear instructions and verified financial evidence, it can contradict itself or make mistakes. AI should support the committee's decision-making process rather than replace the committee's decisions. In conclusion, AI is most valuable when combined with financial calculations, validation, and human judgment.

**Question 3: What is your decision regarding the final AI response, and why?**

My suggestion is to MODIFY before accepting. The contradictory statement connecting ADM's cost-of-capital refresh to a governance trigger needs to be corrected. The limitation regarding date-level versus intraday DGS10 availability needs to be included. Unsupported evidence citations also need to be corrected or removed. Some financial facts were placed under reversal triggers even though they were not actual conditions that would reverse a decision. Accepting the response would overlook known errors, and rejecting the entire response would discard useful information. In conclusion, modifying the response allows us to preserve the benefits of generative AI while maintaining financial accuracy and human oversight.

**Student decision:** **MODIFY BEFORE ACCEPTING**. This is not an acceptance or approval of the Phase 3F response.

### Phase 3G guard repair and proposed correction

The governance guard now recognizes an explicit denial that the endowment governance threshold determines ADM's full cost-of-capital refresh, but still rejects affirmative and conditional links, including `absent a governance trigger`. Numeric-text messages now identify a format violation rather than make a factual finding, and the guard requires the date-level-versus-intraday DGS10 limitation. Regression tests cover correct denial, incorrect linkage, a response containing both a correct denial and a contradiction, required date-level limitation, and retained financial safeguards.

The separately labeled proposed correction artifact is `outputs/ai_review/proposed_correction_20261208T185151Z.json`. It was prepared from `outputs/ai_review/final_review_20261208T162747Z.json` and preserves its raw response and source SHA-256. It contains a per-change before-and-after log with reasons and evidence IDs, an assistance disclosure, the corrected structured response, and `PENDING_STUDENT_APPROVAL` status. Its guard result is **accepted**, but `committee_packet_complete` is **false** because no student approval has been recorded. It is not an unmodified live API response.

The proposed response removes the governance-trigger contradiction and numeric text; adds the date-level/intraday limitation; removes unsupported E1 risk-limit/reversal citations; moves established facts out of reversal triggers; keeps the corrected DGS10 distinction, partial-update limitation, portfolio-level liquidity and aggregate issuer framing, all four unverified mandate requirements, financing-headroom concern, historical-return and residual-equity limitations, and ADM/ETF boundary. It makes no trading, rebalancing, implementation, committee, or final financial decision.

The unmodified Phase 3F response was revalidated separately in `outputs/ai_review/final_review_20261208T162747Z_phase3g_revalidation.json`. It remains rejected and incomplete with five errors: three numeric-format violations, the missing date-level/intraday limitation, and the conditional governance-trigger connection. This revalidation does not modify the original Phase 3F rejection.

The Streamlit saved-artifact workflow now recognizes a proposed correction separately from a live API review, revalidates it using its saved packet, displays its source hash, assistance disclosure, approval status, and correction history, and keeps it incomplete while approval is pending. Three actual live interactions exist in the repository—baseline Phase 3B, revised Phase 3D, and final Phase 3F—and all three original responses remain rejected. Any guard-accepted proposed correction is a separate, pending artifact rather than an approved committee review.

Phase 3G executed `python -m unittest discover -s tests -v` successfully with **46 tests passed** and completed `python -m py_compile app.py src/ai/committee_review.py src/ai/output_guard.py src/ai/review_artifact.py src/ai/human_correction.py scripts/prepare_phase3g_proposed_correction.py scripts/create_human_correction_artifact.py scripts/revalidate_phase3f_ai_review.py` successfully. The proposed correction loaded through the saved-artifact workflow with guard acceptance, six documented changes, `PENDING_STUDENT_APPROVAL`, and `committee_packet_complete` false.

## Phase 3H approved limited evidence review

**Actual student approval statement:** “I have reviewed the proposed corrected AI response and approve it for use as a limited evidence review, subject to the two minor improvements identified. I understand this does not authorize financial implementation.”

The approval date is December 8, 2026. Its status is **APPROVED FOR LIMITED EVIDENCE REVIEW**. This does not accept any original live AI response, authorize financial implementation, approve the entire system for financial decision use, or state the student's final financial recommendation.

Two authorized improvements were completed without other substantive changes: the finalized correction explicitly retains the E3 governance result that committee review is required, and its source live-artifact reference is repository-relative (`outputs/ai_review/final_review_20261208T162747Z.json`) with SHA-256 lineage verification. The original pending proposed artifact remains unchanged.

The finalized artifact is `outputs/ai_review/finalized_correction_20261208T190042Z.json`. It is explicitly labeled `finalized_corrected_ai_review_not_live_api`, preserves the original Phase 3F raw response, retains both prior and finalization change histories, records the approval statement/scope and assistance disclosure, and is not a live API response. The active guard **accepted** its corrected response. The limited AI evidence-review requirement is complete, but `committee_packet_complete` remains **false** because other financial, governance, and human-decision requirements remain unfinished, including the deterministic `DO NOT AUTHORIZE REBALANCE` state.

The Streamlit saved-artifact workflow verifies a repository-relative source path and recorded SHA-256, distinguishes finalized corrections from live responses, displays approval status, assistance disclosure, and correction history, and explicitly keeps the overall committee packet incomplete. Approval cannot mark the unverified liquidity, issuer concentration, derivative exposure, or turnover requirements as verified, and cannot override deterministic financial or governance controls.

Phase 3H executed `python -m unittest discover -s tests -v` successfully with **47 tests passed** and completed compilation checks successfully. The source-path verification test demonstrates fresh-clone portability for repository-relative artifact lineage. The finalized artifact retains the former absolute path only as historical before-text in its change log; its active `source_artifact` field is repository-relative and hash-verified.

## Phase 4 Locked Changed-Input execution

The locked DGS10 prediction was verified in commit `7f218ebb766c3966087d1871b6e4dd37507fd7dd` before the hypothetical scenario executed. The actual execution evidence is `outputs/locked_changed_input_dgs10_20261208T192624Z.json`; the post-execution comparison and limitations are recorded in [Locked Changed-Input Record](locked-changed-input-record.md). The scenario did not make an AI request or alter the verified financial baseline.

The completed scenario evidence is [locked_changed_input_dgs10_20261208T192624Z.json](../outputs/locked_changed_input_dgs10_20261208T192624Z.json). It is a tracked hypothetical sensitivity artifact, not scenario-specific AI approval or verified historical evidence.

## Phase 5 final financial and system-use recommendations

The student’s final [decision memo](decision-memo.md) records **DEFER FINANCIAL IMPLEMENTATION** and **REVISE FOR LIMITED HUMAN-SUPERVISED ANALYTICAL USE**, with the conditions and reversal triggers supplied by the student. The memo does not authorize rebalancing, alter the verified baseline, change the approved limited AI evidence-review scope, or convert any mandate evidence from `UNVERIFIED` to verified. The Streamlit **Committee Decision** tab displays these recommendations alongside the controlling deterministic `COMMITTEE REVIEW REQUIRED` and `DO NOT AUTHORIZE REBALANCE` states. The student's original reference to 48 tests is preserved as historical wording; Phase 5 adds the deterministic recommendation-control regression and reports the current suite result separately.

Phase 5B executed `python -m unittest discover -s tests -v` successfully with **49 tests passed**, completed the relevant Python compilation checks successfully, and verified the decision-memo local links. No live AI request or cold-run testing occurred.

## Phase 6B saved-review presentation safeguards

For the committed deterministic baseline, the Streamlit application now attempts to load the finalized corrected review without credentials only when all of the following are true: it is the finalized correction type, has `APPROVED_FOR_LIMITED_EVIDENCE_REVIEW` status, has a canonical evidence packet matching the active baseline, has a verified repository-relative source hash, and passes the existing output guard again. This does not contact the live API, accept mismatched evidence, make the overall committee packet complete, or override deterministic governance and implementation controls. Repository-relative source verification accepts only an exact hash or an otherwise identical LF/CRLF-normalized artifact, which supports fresh Windows clones without accepting other content changes. Phase 6B added matching-review, mismatched-review, newline-normalization, and full Streamlit rendering regression coverage; the full suite passed with **53 tests**.

## Guard behavior and limitations

The guard requires JSON with evidence assessment, tensions, risks, unsupported assumptions, missing evidence, conditions, reversal triggers, limitations, classifications, and valid stable evidence IDs. It rejects unknown IDs, malformed output, numerical claims in free text, unauthorized rebalance language, claims that ADM represents the ETF portfolio, guarantee language, negative-stock-price language, mixed mandate evidence labeled wholly verified, and omission of essential limitations.

The guard is not a truth oracle. It cannot prove every qualitative statement is supported, detect every paraphrase of an unsafe conclusion, assess source quality beyond the supplied packet, or replace student/committee review. Verified numerical values are rendered from deterministic evidence rather than trusted from AI text.

## Manual fallback protocol

If the API is unavailable, open the exact evidence-grounded prompt in the app, obtain an actual external AI response, and paste its JSON into **Manual AI response JSON**. Record the actual tool/model, interaction date, and fallback reason. The same guard runs, and the response is labeled `manual_supplied`; no mock response is silently substituted.

## Completed Human AI Challenge Record

| Field | Completed student record |
|---|---|
| Exact AI task | Structured Purdue GenAI Studio evidence review of the committed baseline packet. |
| Tool/model and interaction date | Purdue GenAI Studio, `gpt-oss:120b`, December 3, 2026 UTC; preserved artifact above. |
| Actual material claim | Whether the partial DGS10 update satisfies the governance threshold for a full cost-of-capital refresh. |
| Evidence used | E2, E3, E4, E8, and E9. |
| Student decision | MODIFY for this claim only; not approval of the whole response. |
| Resulting revision | Separate purposes of DGS10 are now explicit in the prompt and guard. |

## Financial interpretation retained from Project 1

The negative modeled per-share residual is an enterprise-to-equity bridge result: Project 1's DCF enterprise value plus included cash/securities is below its defined debt and other claims. It is a diagnostic that the selected forecast/bridge assumptions do not support a positive common-equity residual. It is not a literal negative stock price, and the Capstone does not change the original bridge policy.

Endowment modeled return feasibility remains distinct from implementation authorization. Existing liquidity, issuer, underlying-derivative, and turnover evidence gaps remain UNVERIFIED, and the DGS10 governance review gate remains separate.

## Final-status summary

The three preserved live Purdue GenAI Studio responses—the baseline, revised, and final reviews—were all rejected by their applicable safeguards. A separately labeled corrected artifact, not an unmodified live response, passed the guard and is approved only for limited evidence review. That approval does not authorize financial implementation or override `COMMITTEE REVIEW REQUIRED`, `DO NOT AUTHORIZE REBALANCE`, or the four `UNVERIFIED` mandate requirements.

## Snapshot and active-review integrity controls

The committed DGS10 loader now verifies the companion vintage CSV against the evidence JSON's recorded SHA-256, permitting only exact bytes or LF/CRLF newline normalization. It reconstructs the selected observation, value, decision-date cutoff, vintage date, units, and governance result before enabling rate-dependent ADM valuation. Missing, altered, inconsistent, or corrupted evidence is quarantined: ADM's rate-dependent valuation is withheld and endowment implementation remains unauthorized. The digest verifies integrity relative to the committed record; it does not independently authenticate the external ALFRED source or remove the date-level, non-intraday limitation.

The application clears saved-artifact state before a new live request or manual validation. A manually selected artifact can establish active limited AI evidence-review readiness only when it is the finalized correction, has the recorded limited student approval, canonically matches the active deterministic baseline, verifies repository-relative source lineage, and passes the guard again. Rejected, pending, mismatched, historical, or manually supplied responses remain inspectable but cannot inherit a prior approval, complete the overall committee packet, or authorize financial implementation.
