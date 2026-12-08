# Decision Date and Data Boundary — Phase 1

## Unified Capstone cutoff

The proposed unified Capstone decision date is **October 16, 2026**. It is supportable for the Phase 1 rate handoff because the Project 2 ALFRED request for that vintage succeeded and the preserved snapshot identifies a latest eligible DGS10 observation dated October 15, 2026. The record is in `data/dgs10_snapshots/dgs10_2026-10-16_evidence.json`; the normalized source vintage is stored beside it.

| Item | Date / boundary | Treatment |
|---|---|---|
| Capstone decision date | October 16, 2026 | Unified cutoff for the shared rate record. |
| DGS10 observation | October 15, 2026 | Latest nonmissing observation on or before the cutoff in the selected vintage. |
| ALFRED vintage | October 16, 2026 | Actual retrieved evidence, marked date-level only. No intraday availability claim is made. |
| Original Project 1 base market price | September 24, 2026 | Retained Project 1 assumption; not silently refreshed. |
| Original Project 1 final scenario price | October 16, 2026 | Existing Project 1 decision-analysis evidence; this Phase 1 adapter retains copied base-model market capitalization unless a separately documented refresh is approved. |
| Original Project 1 risk-free-rate assumption | September 1, 2026 | Replaced only in the rate-dependent Capstone adapter by the verified DGS10 proxy. |
| Project 2 historical ETF-price cutoff | September 30, 2026 | Committed 61 month-end price rows, used as historical estimates, not a point-in-time backtest. |
| Sponsor/fund evidence | Various dates, several after September 30 | Remains PASS/FAIL/UNVERIFIED exactly as Project 2 implements it; no later holdings are treated as decision-date evidence. |

## Retained assumptions and limitations

The adapter changes only CAPM's risk-free-rate input and its dependent cost of equity. It does not refresh beta, ERP, debt cost, market capitalization, share count, operating assumptions, terminal growth, or Project 2 historical return estimates. DGS10 is a nominal USD Treasury proxy, not a complete cost-of-capital refresh or an ADM credit-spread estimate.

The Project 2 DGS10 governance decision remains a review gate. It does not automatically authorize a rebalance. ADM valuation is corporate-specific and does not alter ETF weights or imply ADM represents the ETF portfolio.

## Final-status update

The proposed October 16, 2026 date subsequently became the committed Capstone financial decision date. The preserved [DGS10 evidence snapshot](../data/dgs10_snapshots/dgs10_2026-10-16_evidence.json) remains date-level evidence and does not establish intraday release-time availability.
