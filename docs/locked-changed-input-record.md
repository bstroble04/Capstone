# Locked Changed-Input Record

## Independent Prediction — Before Execution
For this test, I am selecting the 10-year Treasury rate (DGS10) as my financial input, moving it from its original baseline value of 5.10% down to a proposed value of 4.75%. I predict that lowering this rate will cause ADM's cost of equity to drop from 7.6254% to about 7.28%, its WACC to fall from 6.9779% to roughly 6.69%, and its overall enterprise value to increase from $6,810.28 million up to around $7,299.9 million. Meanwhile, I expect the scholarship endowment's numbers—including its 6.1547% gross return, 6.0547% net return, 4.5804% volatility, and portfolio mix of 70% BIL, 20% VTI, and 10% VXUS—to stay completely the same.   

This happens because ADM's valuation relies directly on the Treasury rate to calculate how expensive it is to borrow or raise money; when interest rates go down, the discount rate drops, which makes the company's future cash flows more valuable today. On the other hand, the endowment's projections are based on past historical market performance rather than today's interest rates, so changing the Treasury rate won't affect those returns. As for the final decisions, lowering the rate below the 5.00% warning threshold will likely clear the governance trigger so that committee review is no longer required. However, the implementation decision will probably remain "Do not authorize rebalance" because the endowment still has three unverified compliance checks blocking it. Finally, I confirm that I have not executed this experiment yet, and the controls are still sitting at the original 5.10% baseline.

## Post-Execution Record

**Locked prediction commit:** [`7f218ebb766c3966087d1871b6e4dd37507fd7dd`](https://github.com/bstroble04/Capstone/commit/7f218ebb766c3966087d1871b6e4dd37507fd7dd) — December 8, 2026, 14:17:12 -05:00. The commit is an ancestor of `origin/main` and predates the experiment execution timestamp below. The original prediction above is preserved exactly as committed.

**Execution timestamp:** 2026-12-08T19:26:24.488352+00:00.

**Chronology:** The execution occurred 552.488352 seconds after the prediction commit, approximately 9 minutes and 12 seconds later.

**Executed artifact:** `outputs/locked_changed_input_dgs10_20261208T192624Z.json`.

### Scenario design and evidence boundary

The designated input was DGS10, changed hypothetically from the committed verified baseline value of 5.10% to 4.75%. All other ADM assumptions, endowment inputs, implementation costs, historical-return data, governance thresholds, allocation constraints, and mandate requirements were held constant. The actual integrated ADM engine recalculated the scenario; the endowment engine reran on the same committed inputs.

This is a hypothetical sensitivity, not a new historical ALFRED observation. It does not modify the preserved DGS10 observation date, vintage date, source snapshot, or verified baseline. The scenario's below-threshold governance result is hypothetical; the actual verified-baseline implementation decision remains `DO NOT AUTHORIZE REBALANCE`.

### Actual results and prediction comparison

| Financial metric | Verified baseline | Original predicted result | Actual hypothetical result | Prediction difference | Assessment |
|---|---:|---:|---:|---:|---|
| DGS10 | 5.10% | 4.75% | 4.75% | 0.00 pp | Supported |
| ADM risk-free rate | 5.10% | Not separately stated | 4.75% | N/A | Input flowed through CAPM as expected |
| ADM cost of equity | 7.6254% | about 7.28% | 7.2754% | -0.0046 pp | Supported |
| ADM WACC | 6.97792254% | roughly 6.69% | 6.68940408% | -0.00059592 pp | Supported |
| ADM enterprise value | $6,810.28m | about $7,299.9m | $7,299.90m | about -$0.0021m | Supported |
| ADM residual equity value per share | -$1.7567 | Not stated | -$0.7409 | N/A | Diagnostic result improved but remained negative |
| ADM accounting and financing validations | All pass | Not stated | All pass | N/A | Supported by actual engine validation |
| Endowment gross expected return | 6.15469301% | 6.1547% | 6.15469301% | about -0.00000699 pp | Supported |
| Endowment net expected return | 6.05469301% | 6.0547% | 6.05469301% | about -0.00000699 pp | Supported |
| Endowment annualized volatility | 4.58039146% | 4.5804% | 4.58039146% | about -0.00000854 pp | Supported |
| ETF weights | BIL 70%, IEF 0%, AGG 0%, VTI 20%, VXUS 10% | BIL 70%, VTI 20%, VXUS 10% | BIL 70%, IEF 0%, AGG 0%, VTI 20%, VXUS 10% | No change | Supported |
| Governance result | COMMITTEE REVIEW REQUIRED | Committee review no longer required | Hypothetical: ELIGIBLE FOR COMMITTEE REVIEW | Directionally supported, hypothetical only | Below-threshold scenario does not alter the verified baseline decision |
| Financial implementation | DO NOT AUTHORIZE REBALANCE | Do not authorize rebalance | DO NOT AUTHORIZE REBALANCE | No change | Supported |

The actual hypothetical ADM scenario used a 4.75% risk-free rate, 7.2754% cost of equity, 6.68940408% WACC, $7,299.8979m enterprise value, and -$0.7409 residual equity value per share. All ADM accounting and financing validations passed. Endowment gross return, net return, volatility, weights, and all mandate statuses were unchanged.

### Mandate, governance, and implementation implications

The four unverified mandate requirements remained unchanged: portfolio-level five-business-day liquidity evidence, single-company issuer aggregation evidence, underlying-fund derivative evidence, and the annual rebalancing/turnover threshold evidence. The original prediction's statement that there were three unverified checks was not supported; there were four.

Hypothetically, lowering DGS10 below the unchanged governance threshold produces `ELIGIBLE FOR COMMITTEE REVIEW`. This is not an actual authorization because the changed value is not verified historical evidence and the unresolved mandate requirements remain. The actual baseline governance result remains `COMMITTEE REVIEW REQUIRED`, and actual financial implementation remains `DO NOT AUTHORIZE REBALANCE`.

### Assistance disclosure and limitations

Codex assisted with execution and comparison after the independent prediction was locked. This assistance did not write or alter the original prediction. No live AI request was made. The scenario is a sensitivity result only; it is not investment advice, does not create new historical evidence, and does not constitute a financial recommendation or implementation authorization.

## Student Post-Execution Reflection

**Assistance disclosure:** ChatGPT provided post-execution reflection questions, brainstorming assistance, grammar corrections, and minor wording improvements. I wrote the reflection after the independent prediction was locked and the experiment was executed. Codex assisted with experiment execution, comparison, and documentation. This reflection is not an AI-off exercise.

**Question 1: How closely did your actual results match your original prediction?**

My actual results matched my original prediction almost completely. My predictions for ADM’s cost of equity, WACC, and enterprise value were all correct within normal rounding. Just as I predicted, the endowment’s expected returns, volatility, and fund mix did not change at all. This showed that I understood how lower discount rates increase a company's value. It also showed how one shared interest rate affects different parts of the financial system in completely different ways.

**Question 2: What did you get wrong, and what did you learn?**

I got a few important details wrong in my original prediction, which taught me a lot about how the rules work. First, I thought there were only three unverified compliance rules blocking the endowment, when there were actually four: liquidity, issuer concentration, underlying derivatives, and turnover. I also learned that dropping the interest rate below the 5.00% threshold does not automatically approve the plan—it makes it eligible for committee review instead of requiring a review. On top of that, I realized that the Treasury rate only directly changes ADM’s cost of equity in this model, not its assumed cost of debt. Most importantly, I learned that running a hypothetical rate test cannot replace real, verified historical data.

**Question 3: How does this experiment affect your confidence in the integrated financial system?**

This test made me feel much more confident in how the financial system's calculations and safety checks work together. The system reacted consistently to the new interest rate, updating ADM's company value without incorrectly changing the endowment's investments. The governance rules also adjusted properly to the lower rate, while the system continued to block unauthorized changes despite the higher company valuation. Seeing the calculations and safeguards work as expected definitely built my trust in the model. Even so, a successful test run does not fix missing data or make up for the model's other limitations.
