# FIN 43900 Capstone Submission Manifest

**Student:** Brianna Stroble
**Course:** FIN 43900 — Fall 2026
**Project:** Integrated Financial Analysis System

**AI-use disclosure:** AI tools assisted with software development, testing, documentation, guarded qualitative evidence review, transcript cleanup, and submission navigation. Live AI output is preserved separately from human-corrected review artifacts, and AI-generated conclusions were challenged through human review and deterministic safeguards.

**Student responsibility and educational-purpose disclosure:** The financial analysis, final decisions, and recorded presentations are the student's own. This project is educational only and does not constitute investment advice, an offer, or a recommendation to buy or sell securities.

## Repository and application

- [Capstone GitHub repository](https://github.com/bstroble04/Capstone)
- [README and startup instructions](https://github.com/bstroble04/Capstone/blob/main/README.md)
- [Streamlit application entry point](https://github.com/bstroble04/Capstone/blob/main/app.py)
- Start locally with the README command: `streamlit run app.py`.

## Financial components and shared evidence

- [Reused-component lineage](https://github.com/bstroble04/Capstone/blob/main/docs/reuse-and-lineage.md)
- [Corporate-finance ADM engine](https://github.com/bstroble04/Capstone/blob/main/src/corporate/adm_integrated_model.py)
- [Investment-management engine](https://github.com/bstroble04/Capstone/blob/main/src/investment/project2_engine.py)
- [Cross-component integration](https://github.com/bstroble04/Capstone/blob/main/src/integration/integration_engine.py)
- [Committed baseline and DGS10 snapshot verification](https://github.com/bstroble04/Capstone/blob/main/src/integration/baseline.py)
- [Verified DGS10 evidence JSON](https://github.com/bstroble04/Capstone/blob/main/data/dgs10_snapshots/dgs10_2026-10-16_evidence.json) and [committed vintage CSV](https://github.com/bstroble04/Capstone/blob/main/data/dgs10_snapshots/dgs10_2026-10-16_vintage.csv)
- [Decision-date and data-boundary record](https://github.com/bstroble04/Capstone/blob/main/docs/decision-date-and-data-boundary.md)

## Generative AI workflow and human review

- Load-bearing generative-AI function: [`generate_committee_review()`](https://github.com/bstroble04/Capstone/blob/main/src/ai/committee_review.py#L65-L89)
- [Deterministic AI output guard](https://github.com/bstroble04/Capstone/blob/main/src/ai/output_guard.py)
- [AI validation and human-review record](https://github.com/bstroble04/Capstone/blob/main/docs/validation-and-ai-use.md)
- Original rejected live reviews: [baseline](https://github.com/bstroble04/Capstone/blob/main/outputs/ai_review/baseline_review_20261203T154913Z.json), [revised](https://github.com/bstroble04/Capstone/blob/main/outputs/ai_review/revised_review_20261208T161215Z.json), and [final](https://github.com/bstroble04/Capstone/blob/main/outputs/ai_review/final_review_20261208T162747Z.json)
- [Finalized human-corrected limited evidence review](https://github.com/bstroble04/Capstone/blob/main/outputs/ai_review/finalized_correction_20261208T190042Z.json)

The finalized correction is approved only for limited evidence review. It does not authorize financial implementation, override deterministic governance controls, or establish that the overall committee packet is complete.

## Decisions, experiment, and validation

- [Committee decision memo](https://github.com/bstroble04/Capstone/blob/main/docs/decision-memo.md)
- [Locked Changed-Input Record](https://github.com/bstroble04/Capstone/blob/main/docs/locked-changed-input-record.md)
- [Original locked prediction commit](https://github.com/bstroble04/Capstone/commit/7f218ebb766c3966087d1871b6e4dd37507fd7dd)
- [Executed hypothetical experiment artifact](https://github.com/bstroble04/Capstone/blob/main/outputs/locked_changed_input_dgs10_20261208T192624Z.json)
- [Cross-component and snapshot-integrity tests](https://github.com/bstroble04/Capstone/blob/main/tests/test_integration.py)
- [Automated AI-review and artifact tests](https://github.com/bstroble04/Capstone/blob/main/tests/test_ai_review.py)
- [Streamlit rendering and stale-approval reset tests](https://github.com/bstroble04/Capstone/blob/main/tests/test_app_rendering.py)
- [Cold-run and rendering validation](https://github.com/bstroble04/Capstone/blob/main/docs/cold-run-validation.md)
- [Full automated-test directory](https://github.com/bstroble04/Capstone/tree/main/tests)
- [Student-reviewed launch post](https://github.com/bstroble04/Capstone/blob/main/docs/launch-post.md)

## Videos and transcripts

| Video | Direct video link | Transcript |
|---|---|---|
| Video 1 — How I Built It With AI | https://youtu.be/V_A0S8HMiwQ | [Markdown transcript](https://github.com/bstroble04/Capstone/blob/main/docs/transcripts/video-1-transcript.md) |
| Video 2 — Technical Overview | https://youtu.be/tqOSM4q6nLg | [Markdown transcript](https://github.com/bstroble04/Capstone/blob/main/docs/transcripts/video-2-transcript.md) |
| Video 3 — Committee Presentation | https://youtu.be/Fpw7CRbCKPU | [Markdown transcript](https://github.com/bstroble04/Capstone/blob/main/docs/transcripts/video-3-transcript.md) |

The listed durations are the Teams recording durations reported in the source transcript files. YouTube playback duration, visibility, and captions have not been independently verified here.

## Final recommendations and material limitations

- **Financial implementation recommendation:** **DEFER FINANCIAL IMPLEMENTATION.**
- **System-use recommendation:** **REVISE FOR LIMITED HUMAN-SUPERVISED ANALYTICAL USE.**

The deterministic baseline remains `COMMITTEE REVIEW REQUIRED` and `DO NOT AUTHORIZE REBALANCE`. The four unresolved mandate requirements are portfolio-level five-day liquidity, aggregate single-company issuer concentration, underlying derivatives compliance, and annual turnover against the threshold with a prior approved allocation. Other material limitations include date-level rather than intraday DGS10 availability, model sensitivity, non-guaranteed historical modeled returns, no completed scholarship-spending-sustainability simulation, and the continuing need for human oversight of qualitative AI reasoning.
