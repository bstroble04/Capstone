# Clean-Environment Cold-Run Validation

**Test type:** Codex-assisted clean-environment reproduction. This was not an independent human test and did not make a live AI request.

**Tested commit:** [`baf327ec5e428da1b2851bba1430b94cc661f822`](https://github.com/bstroble04/Capstone/commit/baf327ec5e428da1b2851bba1430b94cc661f822), cloned from `https://github.com/bstroble04/Capstone.git`.

**Clean-clone location:** a fresh Windows temporary directory, `%TEMP%\fin43900-capstone-coldrun-20261208T145951\Capstone`, outside the Capstone, Project1, and Project2 directories. The clone directory was created at `2026-12-08T14:59:51.4479234-05:00`; validation completed at `2026-12-08T20:05:48.3874703Z`.

## Environment and isolation

- Operating system: Microsoft Windows 11 Home, version 10.0.26300.
- Python: 3.13.15.
- A new `.venv` was created inside the clean clone.
- No original Capstone virtual environment, Project1/Project2 files, `.env`, API credential, or untracked development file was copied into the clone.
- The clone did not contain sibling `Project1` or `Project2` directories. It was tested solely from committed repository contents.

## Commands executed and results

| Command | Actual result |
|---|---|
| `git clone https://github.com/bstroble04/Capstone.git %TEMP%\fin43900-capstone-coldrun-20261208T145951\Capstone` | Succeeded; cloned HEAD was `baf327ec5e428da1b2851bba1430b94cc661f822`. |
| `py -3.13 -m venv .venv` | Succeeded. |
| `.\.venv\Scripts\Activate.ps1` | Succeeded; active Python reported 3.13.15. |
| `python -m pip install --upgrade pip` | Succeeded; installed pip 26.3. |
| `python -m pip install -r requirements.txt` | Succeeded in the fresh virtual environment; Streamlit, pandas, requests, yfinance, python-dotenv, and transitive dependencies installed. |
| `python scripts\generate_baseline_output.py` | Succeeded; recalculated the deterministic baseline from the committed evidence and engines. |
| `python scripts\execute_locked_changed_input.py --prediction-commit 7f218ebb766c3966087d1871b6e4dd37507fd7dd --scenario-rate 4.75` | Succeeded; created a separate temporary-clone reproduction artifact at `outputs/locked_changed_input_dgs10_20261208T200358Z.json`. |
| `python -m unittest discover -s tests -v` | Succeeded: 49 passed, 0 failed, 0 skipped. |
| `python -m py_compile app.py src\integration\baseline.py src\integration\adm_rate_adapter.py src\integration\hypothetical_scenario.py src\integration\decision_recommendations.py src\ai\committee_review.py src\ai\output_guard.py scripts\generate_baseline_output.py scripts\execute_locked_changed_input.py` | Succeeded. |
| `streamlit run app.py` | Succeeded; local server started on port 8501. A local HTTP request returned status 200. |

## First observed failure and correction

No failure was observed while following the README setup and baseline workflow. No correction to README.md or project code was necessary.

## Deterministic baseline reproduction

`scripts/generate_baseline_output.py` executed the clean clone's financial engines and wrote the clone's `outputs/phase2_baseline.json`. The following calculations matched the committed baseline within numerical tolerance (absolute tolerance `1e-10` for decimal calculations; exact match for decisions, status counts, and weights).

| Measure | Clean-clone calculated result | Comparison |
|---|---:|---|
| Financial decision date | 2026-10-16 | Exact match |
| DGS10 | 5.10% | Exact match |
| ADM cost of equity | 7.6254% | Match |
| ADM WACC | 6.97792254% | Match |
| ADM enterprise value | $6,810.28 million | Match |
| ADM residual equity value per share | -$1.7567 | Match |
| Endowment gross return | 6.15469301% | Match |
| Endowment net return | 6.05469301% | Match |
| Endowment annualized volatility | 4.58039146% | Match |
| ETF allocation | BIL 70%, VTI 20%, VXUS 10%, IEF 0%, AGG 0% | Exact match |
| Mandate checks | 7 pass, 4 unverified, 0 fail | Exact match |
| Governance | `COMMITTEE REVIEW REQUIRED` | Exact match |
| Implementation | `DO NOT AUTHORIZE REBALANCE` | Exact match |

The original committed [baseline artifact](../outputs/phase2_baseline.json) and [historical DGS10 snapshot](../data/dgs10_snapshots/dgs10_2026-10-16_evidence.json) were not modified in the original repository.

## Locked Changed-Input reproduction

The tracked [original executed experiment artifact](../outputs/locked_changed_input_dgs10_20261208T192624Z.json) was available in the clean clone. The reproduction used the documented script and wrote a new artifact only inside the temporary clone; it is not the original locked experiment and does not alter its prediction, timestamp, or evidence.

| Measure | Clean-clone hypothetical result | Comparison |
|---|---:|---|
| Hypothetical DGS10 | 4.75% | Match |
| ADM WACC | 6.68940408% | Match |
| ADM enterprise value | $7,299.90 million | Match |
| Enterprise-value change | +$489.62 million | Match |
| Endowment return, volatility, and weights | Unchanged | Exact match to baseline |
| Hypothetical governance | `ELIGIBLE FOR COMMITTEE REVIEW` | Match |
| Actual financial implementation | `DO NOT AUTHORIZE REBALANCE` | Exact match |

The reproduced rate is a hypothetical sensitivity only. It does not replace the verified historical DGS10 record or create financial implementation authority. See the preserved [Locked Changed-Input Record](locked-changed-input-record.md).

## AI evidence without credentials

The clean clone had no `.env`; the application configuration reported that the API was not configured. Without a credential or live request, the clone could inspect all three preserved live AI responses—[baseline](../outputs/ai_review/baseline_review_20261203T154913Z.json), [revised](../outputs/ai_review/revised_review_20261208T161215Z.json), and [final](../outputs/ai_review/final_review_20261208T162747Z.json)—as well as the [finalized corrected review](../outputs/ai_review/finalized_correction_20261208T190042Z.json), its limited approval status, the [output guard](../src/ai/output_guard.py), and [AI validation documentation](validation-and-ai-use.md). The finalized corrected review revalidated successfully against its saved evidence packet and its repository-relative source lineage verified successfully.

This confirms preserved-evidence inspection, not generation of a new live AI response. A new live review still requires a user's own locally configured credential and an explicit user-triggered request.

## Streamlit result and scope of inspection

The README command `streamlit run app.py` started successfully in the clean clone, and `http://localhost:8501` returned HTTP 200. No external financial service or live AI service was required to start the application or calculate the committed baseline. The source, data, output artifacts, and AI evidence were all available from the clone; no original Project1 or Project2 directory was present or required.

Browser automation was unavailable in this validation environment, so the tabs were not visually or interactively inspected. Server startup and local HTTP responsiveness are the observed application results; this record does not claim a visual tab review.

## Preservation and remaining limitations

The original repository's committed deterministic baseline, DGS10 snapshot, locked prediction, original executed changed-input artifact, three live AI responses, finalized corrected AI review, and student financial/system-use recommendations were checked unchanged before this documentation was added. Project1 and Project2 remained clean.

A new user can reproduce the committed financial results and start the local application using the GitHub repository and README instructions alone in this tested environment. Remaining limitations are unchanged: four mandate requirements remain unverified, committee review remains required, financial implementation remains unauthorized, the AI review is limited evidence review only, and no independent human cold-run, video, launch post, or submission-manifest evidence is claimed here.

## Student visual inspection and Phase 6B presentation follow-up

On December 8, 2026, the student personally opened the Streamlit application and navigated through all six tabs. Screenshots were reviewed with ChatGPT assistance. The visible financial results, governance states, student recommendations, and locked changed-input results matched the documented baseline. The initial committee-decision screen did not have a saved accepted AI review loaded, which led to the targeted presentation improvements recorded below.

This visual inspection is distinct from the earlier Codex-assisted clean-environment reproduction. Neither activity constitutes independent third-party human cold-run testing.

Phase 6B adds a credential-free initialization path for the preserved finalized, human-corrected AI review only when its evidence packet canonically matches the active deterministic baseline, its repository-relative source hash verifies, its existing output guard passes again, and its status remains `APPROVED_FOR_LIMITED_EVIDENCE_REVIEW`. Mismatched, invalid, pending, or rejected reviews are not automatically accepted. The application now more clearly displays ADM headroom and valuation context, endowment cushions and unresolved requirements, deterministic governance and implementation gates, and the locked experiment's calculated valuation/WACC changes.

The first Phase 6B regression attempt did not load the finalized artifact because JSON serialization renders validation-year keys as strings while a fresh engine run uses integer keys. The comparison was corrected to use canonical sorted JSON; no financial evidence, source-hash, approval-status, packet-content, or guard requirement was weakened.

The first attempt to overlay the uncommitted revision onto the original temporary clone also failed because the Windows checkout had CRLF conversion while the generated patch context was LF. A second temporary local source copy was created from the same committed GitHub revision and received only the intended Phase 6 files; it reused the already fresh Phase 6A virtual environment and was not represented as a GitHub-cloned revised commit. In that fresh Windows checkout, the preserved source artifact differed only by Git newline conversion. Source-lineage verification was repaired to accept an exact stored hash or a canonical LF/CRLF-only equivalent; any non-newline content difference still fails verification.

The revised, uncommitted local source copy passed all **52 tests**, compilation checks, credential-free finalized-review autoload checks, and a local Streamlit startup/HTTP 200 check. The autoloaded correction reported `APPROVED_FOR_LIMITED_EVIDENCE_REVIEW`, a fresh guard pass, and newline-normalized source lineage. The student has not yet personally tested the new presentation improvements.

## Urgent Phase 6B rendering regression and correction

After the Phase 6B presentation changes, the student observed a real Streamlit rendering failure on every tab: `KeyError: '2026'` at `app.py` line 121 while displaying ADM financing headroom. Investigation of the actual baseline object found that the financial-engine validation dictionary uses integer year keys (`2026` through `2030`), while the new display code incorrectly used string keys (`"2026"` and `"2030"`). The correction changes only the two presentation lookups to integer keys. It does not alter headroom values, financial calculations, or preserved evidence.

The prior HTTP 200 server-start check did not execute the Streamlit script body and therefore did not detect this UI rendering error. A new [`test_app_rendering.py`](../tests/test_app_rendering.py) uses Streamlit's `AppTest` framework to execute `app.py`. It asserts six tabs and no application exceptions; verifies the ADM headroom metrics, endowment cushion, deterministic governance/implementation states, locked-experiment metrics, and credential-free automatic loading of the approved saved correction. After correcting one test assertion to match the established `DO NOT AUTHORIZE REBALANCE` wording, the complete suite passed with **53 tests**, and compilation checks passed. No live AI request was made.

## Phase 6C final visual corrections

The student personally reviewed the revised Streamlit application after the headroom fix. The prior `KeyError` was no longer visible; ADM headroom displayed correctly, the endowment allocation chart rendered, and the Committee Decision tab displayed the automatically loaded approved AI review, financial restrictions, student recommendations, conditions, and reversal triggers. ChatGPT assisted with reviewing the student's screenshots and identified two chart-presentation improvements: the ADM enterprise-value chart stacked original and integrated values into one visual total, and the allocation chart did not make its percentage-axis convention explicit.

Phase 6C changes only those charts. The ADM chart now uses one value series indexed by `Original ADM` and `Integrated Baseline`, so the two USD-million valuations render as separate, non-additive bars. The allocation chart retains the calculated fractional ETF weights and uses a built-in Vega-Lite quantitative scale from zero to one with percentage-formatted ticks. The student has not yet personally reviewed these final chart corrections. No financial calculation, evidence artifact, recommendation, or authorization state changed.

## Phase 6D final screenshot review and zero-axis adjustment

The student personally reviewed both corrected charts in the running Streamlit application and provided screenshots for ChatGPT-assisted visual verification. The ADM enterprise-value chart displayed separate, non-additive valuations, and the endowment allocation chart displayed the existing portfolio weights on a zero-to-one-hundred-percent scale. The student then requested one final presentation adjustment: the ADM enterprise-value chart vertical axis now explicitly starts at zero so the visual comparison does not exaggerate the difference between valuations. The chart retains the same calculated values and labels. This record does not claim that an independent third party reproduced the project or that the student has visually reviewed this final zero-axis adjustment after it was applied.
