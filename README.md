**AI use disclosure:** AI tools assisted with software development, testing, documentation, and guarded evidence-review analysis; the saved artifacts identify live AI output separately from human-approved corrections.

**Student responsibility and educational-use disclosure:** The financial analysis and decisions are the student's own. This FIN 43900 project is educational only, not investment advice, an offer, or a recommendation to buy or sell securities.

# FIN 43900 Capstone - Integrated Financial Analysis System

This integrated financial application reuses Project 1 ADM corporate-finance logic and Project 2 scholarship-endowment logic. A verified point-in-time DGS10 record is passed into ADM's CAPM risk-free-rate input; it does not alter ETF weights or make ADM representative of the endowment portfolio. The guarded Purdue GenAI Studio qualitative evidence review is required for an AI-reviewed committee packet; a new live request is optional only when a preserved, baseline-matching, freshly validated review is already available. Local credentials remain untracked.

Phase 3 adds a load-bearing, guarded AI evidence review. Three preserved live responses were rejected by the guard. A separately labeled, AI-assisted corrected evidence review is approved only for limited evidence-review use; it does not authorize financial implementation or complete the overall committee packet. Deterministic calculations remain available without AI credentials; guarded AI readiness requires a matching artifact, source-lineage verification, fresh guard acceptance, and the recorded limited human approval. Neither AI readiness nor human approval overrides the deterministic `COMMITTEE REVIEW REQUIRED`, `DO NOT AUTHORIZE REBALANCE`, or unresolved-mandate controls.

## Decision-date integration and limits

The committed financial decision date is **October 16, 2026**. The verified DGS10 observation is from October 15 in the October 16 ALFRED vintage. ADM uses the 5.10% DGS10 rate as the nominal CAPM risk-free-rate proxy, affecting cost of equity, WACC, and DCF valuation. The endowment uses that same rate only as a governance signal against its 5.00% threshold; it does not replace historical ETF return estimates. The source is date-level evidence, not intraday release-time evidence.

The retained endowment allocation is 70% BIL, 20% VTI, and 10% VXUS, with modeled net return of approximately 6.0547% and modeled volatility of approximately 4.5804%. These historical modeled results are not guarantees. Seven mandate checks pass, four remain unverified, and the deterministic results remain `COMMITTEE REVIEW REQUIRED` and `DO NOT AUTHORIZE REBALANCE`.

## Launch

Use Python 3.13 or later.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

The default application path requires no API key or network call. It loads the committed ALFRED DGS10 snapshot for October 16, 2026 and executes the copied financial engines. An optional, clearly labeled user-initiated retrieval control is separate from this baseline and does not overwrite it.

## Validate

```powershell
python -m unittest discover -s tests -v
```

This includes retained Project 2 regression tests, retained Project 1 permitted validation, and Capstone handoff/quarantine tests. It does not execute, design, or modify the Capstone Locked Changed-Input experiment.

## AI evidence artifacts

Saved artifacts under `outputs/ai_review/` preserve the three live Purdue GenAI Studio interactions, their guard outcomes, revalidations, and the separately labeled finalized corrected review. The load-bearing live-review function is [`generate_committee_review`](src/ai/committee_review.py) and the deterministic [output guard](src/ai/output_guard.py) independently validates the saved structured response. The Streamlit **AI Evidence Review** tab loads and revalidates saved artifacts; for the committed baseline only, it can automatically display the preserved finalized correction after baseline matching, source-lineage verification, and guard validation. It never treats that limited approval as financial implementation authority. See [AI validation and use record](docs/validation-and-ai-use.md).

## Locked Changed-Input Experiment

The completed DGS10 sensitivity is recorded in [locked-changed-input-record.md](docs/locked-changed-input-record.md) and its [executed JSON artifact](outputs/locked_changed_input_dgs10_20261208T192624Z.json). Launch the app normally and open **Locked Experiment** to inspect the read-only comparison. The changed DGS10 rate is hypothetical; it does not replace the committed ALFRED snapshot, validate a new AI review, or authorize implementation.

To reproduce the saved scenario without a network or AI request:

```powershell
python scripts\execute_locked_changed_input.py --prediction-commit 7f218ebb766c3966087d1871b6e4dd37507fd7dd --scenario-rate 4.75
```

## Final committee recommendations

The student’s final [decision memo](docs/decision-memo.md) recommends **DEFER FINANCIAL IMPLEMENTATION** and **REVISE FOR LIMITED HUMAN-SUPERVISED ANALYTICAL USE**. These recommendations remain subordinate to deterministic controls: the verified baseline is `COMMITTEE REVIEW REQUIRED` and `DO NOT AUTHORIZE REBALANCE`; four mandate requirements remain unverified. The Streamlit **Committee Decision** tab displays the recommendations, conditions for reconsideration, reversal triggers, and the controlling deterministic state.

To regenerate the committed machine-readable baseline without contacting any API:

```powershell
python scripts\generate_baseline_output.py
```

The visible result is [phase2_baseline.json](outputs/phase2_baseline.json). See [Phase 2 validation](docs/phase2-validation.md) for actual command results and limitations.

## Purdue GenAI Studio setup for a new live review

The deterministic baseline, preserved AI artifacts, locked experiment, and automated tests do not require credentials. A new live, user-triggered review requires the user's own local configuration; it is not required when the preserved approved review remains baseline-matching and validates again. To enable a new live review locally, copy `.env.example` to a local `.env` file; the example contains placeholders only and `.env` remains ignored. You may instead set these PowerShell environment variables for the current session only:

```powershell
$env:GENAI_API_KEY = "your-local-key"
$env:PURDUE_GENAI_MODEL = "an-ID-returned-by-your-account-model-list"
$env:PURDUE_GENAI_BACKEND = "vllm"
```

Obtain the key in GenAI Studio **Settings → Account → API Keys**. Use `GET https://genai.rcac.purdue.edu/api/models` with your own key to select a model ID available to your account; do not guess or hard-code an ID. Set the backend to `vllm` or `ollama` according to that model's RCAC hosted-model documentation. The app sends one non-streaming request only after **Request AI evidence review** is clicked. See [validation-and-ai-use.md](docs/validation-and-ai-use.md).

## Evidence and documentation index

- [Final committee decision memo](docs/decision-memo.md)
- [Validation and AI-use record](docs/validation-and-ai-use.md), including the human challenge, correction, and limited approval
- [Clean-environment and Streamlit validation](docs/cold-run-validation.md)
- [Locked Changed-Input Record](docs/locked-changed-input-record.md) and [executed hypothetical artifact](outputs/locked_changed_input_dgs10_20261208T192624Z.json)
- [Original live AI review](outputs/ai_review/baseline_review_20261203T154913Z.json), [revised live AI review](outputs/ai_review/revised_review_20261208T161215Z.json), [final live AI review](outputs/ai_review/final_review_20261208T162747Z.json), and [finalized corrected review](outputs/ai_review/finalized_correction_20261208T190042Z.json)
- [AI-assisted launch post personally reviewed and approved for course submission](docs/launch-post.md)

## Final submission materials

- [Submission manifest](docs/submission-manifest.md)
- Videos: [How I Built It With AI](https://youtu.be/V_A0S8HMiwQ), [Technical Overview](https://youtu.be/tqOSM4q6nLg), and [Committee Presentation](https://youtu.be/Fpw7CRbCKPU)
- Transcripts: [Video 1](docs/transcripts/video-1-transcript.md), [Video 2](docs/transcripts/video-2-transcript.md), and [Video 3](docs/transcripts/video-3-transcript.md)
- [Decision memo](docs/decision-memo.md), [AI validation and use](docs/validation-and-ai-use.md), and [launch post](docs/launch-post.md)

The videos are complete submission materials. The listed Teams recording durations are transcribed from their source files; YouTube playback duration, visibility, and captions are not independently verified here.

Remaining limitations include unresolved mandate evidence, date-level rather than intraday Treasury availability, model sensitivity, non-guaranteed historical return estimates, and the need for sustained human oversight of AI qualitative reasoning. The completed cold run was Codex-assisted, not independent third-party validation.

## Repository map

- `src/corporate/` — Project 1 ADM model plus package-import adaptation.
- `src/investment/` — Project 2 endowment engine, DGS10 logic, and source-derived modules.
- `src/integration/` — shared DGS10 evidence, ADM CAPM adapter, and deterministic integration engine.
- `data/` — committed Project 2 prices and DGS10 provenance snapshots.
- `tests/` — retained and new ordinary unit/integration tests.
- `docs/` — decision-date, reuse, and source-documentation records.

See [reuse-and-lineage.md](docs/reuse-and-lineage.md) and [decision-date-and-data-boundary.md](docs/decision-date-and-data-boundary.md).
