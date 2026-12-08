# Connecting Corporate Finance, Investment Decisions, and AI: My FIN 43900 Capstone

**AI use disclosure:** AI tools assisted with code development, financial model integration, debugging, validation, qualitative evidence review, brainstorming, and documentation. AI-generated conclusions were challenged and corrected through human review and deterministic safeguards.

**Student responsibility and educational-use disclosure:** The financial analysis and final decisions are my own. This FIN 43900 project is educational only, not investment advice, an offer, or a recommendation to buy or sell securities.

**Status:** AI-assisted launch post personally reviewed and approved by the student for course submission.

For my FIN 43900 Capstone, I wanted to explore how corporate finance, investment management, and AI could work together to support better financial decisions without replacing human judgment. The project combines my ADM corporate-finance model with my scholarship-endowment investment model. The endowment has a $50 million starting value, ten-year horizon, $2 million annual scholarship requirement, 6% net-return objective, and minimum reserve allocation.

The shared input is the 10-year Treasury rate, DGS10. I preserved a 5.10% October 15, 2026 observation in the October 16 ALFRED vintage. In ADM, DGS10 is the CAPM risk-free-rate proxy, affecting cost of equity, WACC, and DCF valuation. In the endowment, it is compared with a 5% governance threshold; it does not replace historical ETF-return inputs. Sharing an input does not mean the two models follow the same decision rules.

The integrated ADM result uses a 7.6254% cost of equity and approximately 6.9779% WACC, producing enterprise value of approximately $6,810.28 million. The higher verified rate makes this lower than the original model's approximately $7,299.90 million. Negative residual equity per share is a valuation-bridge result, not a literal negative stock price. All six accounting and financing validations pass, but facility headroom declines and the DCF remains sensitive to assumptions and terminal value.

The endowment allocation is 70% BIL, 20% VTI, and 10% VXUS. BIL is a Treasury-bill ETF, not literal cash. The model produces a 6.1547% gross expected return, 6.0547% net expected return after the 10-basis-point planning cost, and 4.5804% annualized volatility. The net return clears the 6% target by only about 5.47 basis points, and modeled historical returns are not guarantees.

Most importantly, meeting a return target does not establish implementation authorization. Seven mandate checks pass, but four remain unverified: portfolio-level five-day liquidity, aggregate single-company issuer concentration, underlying derivatives exposure, and turnover against the 25% threshold. Because DGS10 is above the governance threshold, the baseline result is COMMITTEE REVIEW REQUIRED. Because evidence remains incomplete, the implementation result is DO NOT AUTHORIZE REBALANCE.

I added a guarded generative-AI evidence-review workflow to organize tensions, missing evidence, limitations, and decision conditions; it does not calculate the portfolio or authorize implementation. In one response, the AI incorrectly connected the endowment governance threshold to whether ADM needed a full cost-of-capital refresh. I challenged that claim because the threshold governs endowment review while DGS10 is a partial ADM CAPM/WACC/DCF update. The output guard, my documented challenge, and a transparent correction made that distinction explicit. All three live AI responses were rejected. The corrected review has limited evidence-review approval.

After committing my independent prediction, I hypothetically changed DGS10 from 5.10% to 4.75% while holding other assumptions constant. ADM WACC fell by about 28.85 basis points and enterprise value increased by about $489.62 million. Endowment allocation, returns, and volatility stayed unchanged because historical inputs were unchanged. Hypothetical governance became eligible for committee review, but actual implementation remained unauthorized. I also learned that there were four unverified mandate requirements, not three as I originally predicted.

Another important safeguard is the cross-component missing-vintage failure test. If verified shared-rate evidence is unavailable, the system withholds ADM's rate-dependent valuation and prevents endowment rebalancing authorization. That test showed me that good integration is not only about passing data between models; it is also about failing safely when evidence is missing.

My final financial recommendation is to DEFER FINANCIAL IMPLEMENTATION while keeping the fund mix available for review. My system-use recommendation is to REVISE FOR LIMITED HUMAN-SUPERVISED ANALYTICAL USE. I would reconsider after verifying the four missing mandate requirements, completing committee review, obtaining updated implementation-date evidence, independently reproducing the system, and resolving material AI-reasoning issues. I would reconsider the financial proposal if the modeled net return falls below 6% or any mandate requirement fails. Similarly, I would recommend rejecting the system if it continues producing unsupported financial claims after revisions.

One of my biggest takeaways from this project is that getting a financial model to produce a result does not necessarily mean that result is enough to make a decision. Throughout this project, I learned the importance of understanding the assumptions behind financial models, verifying the information being used, and recognizing their limitations. I also learned that while AI can be a valuable tool for financial analysis, it still requires human judgment, validation, and accountability.

Repository: [github.com/bstroble04/Capstone](https://github.com/bstroble04/Capstone)

Supporting evidence: [decision memo](decision-memo.md), [AI validation record](validation-and-ai-use.md), [locked experiment record](locked-changed-input-record.md), [executed experiment artifact](../outputs/locked_changed_input_dgs10_20261208T192624Z.json), and [cold-run validation](cold-run-validation.md).
