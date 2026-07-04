# Executive Memo: Bank Loan Portfolio Optimization

**To:** Chief Risk Officer
**From:** Data Analytics Team
**Date:** [Current Date]
**Subject:** Strategic Underwriting Policy Adjustments to Improve Portfolio Profitability

---

## 1. Executive Summary & Recommendation

Based on a comprehensive analysis of 500,000 historical consumer loans, the bank's current retail loan portfolio is experiencing a **blended default rate of 20.15%**. Due to low historical recovery rates on defaulted principal (~7.77%), the expected interest revenue across the portfolio is insufficient to offset the cost of capital and default write-offs, resulting in a net negative expected profit.

**Recommendation:** We strongly recommend implementing **Policy A: Halting Origination for Grade F and Grade G Loans.**
*   **Impact:** Eliminating these two tranches reduces origination volume by less than 3%, but increases overall portfolio Net Profit by **$78.1 Million**.
*   **Implementation:** Immediate update to the automated underwriting engine to automatically decline or refer applications scoring in the F or G risk bands.

## 2. Situation & Analysis

Our team constructed a normalized cloud database and analyzed the portfolio using both SQL-based cohort tracking and statistical modeling. We evaluated the portfolio across multiple dimensions (Credit Grade, Loan Purpose, Income, and Geography) to isolate the drivers of default.

### Key Findings
1.  **Risk is Non-Linear at the Tail:** While default rates scale linearly from Grade A (6.04%) to Grade E (41.44%), Grades F and G represent a disproportionate cliff in credit quality. Both grades experience default rates exceeding 50%, with G5 reaching 65.22%.
2.  **Yield Does Not Compensate for Tail Risk:** The average interest rate for F/G loans (24-28%) is not high enough to compensate for a >50% probability of default, especially given our historical recovery rate of just 7.77% on charged-off principal.
3.  **Income acts as a Secondary Mitigant:** Statistical ANOVA testing (controlling for Debt-to-Income ratio) confirmed that lower absolute income bands correlate strongly with higher defaults, independent of DTI.

### Vintage Cohort Curves
Tracking origination cohorts by "Months on Book" reveals that defaults for high-risk segments accelerate rapidly between months 6 and 18 before plateauing. This indicates that poor credit decisions manifest quickly on the balance sheet.

## 3. Simulated Business Impact (The Trade-Off)

We built an interactive Policy Simulator to test three different underwriting interventions against the current baseline.

| Metric | Current Baseline | Policy A (Reject F & G) | Delta |
| :--- | :--- | :--- | :--- |
| **Origination Volume** | $5.73 Billion | $5.53 Billion | -$200 Million |
| **Blended Default Rate** | 20.15% | 19.30% | -0.85% |
| **Simulated Net Profit** | -$789.5 Million | -$711.3 Million | **+$78.2 Million** |

*Note: Profit calculated row-by-row as `Expected Interest - (Volume * 4% Cost of Capital) - (Defaulted Principal * 92.23% Loss Given Default)`. Interest revenue is only recognized for non-defaulted loans.*

While Policy A requires sacrificing $200 million in topline origination volume, it improves the bottom line by **$78.2 million** by avoiding guaranteed losers that consume capital but yield zero interest.

Alternatively, Policy C (enforcing a strict minimum income gate of $40,000) was also simulated but rejected: it caused a massive 30% drop in origination volume and disproportionately penalized prime borrowers who had low incomes but spotless credit histories.

## 4. Implementation Risks & Next Steps

If the recommendation to halt F and G originations is approved, we must manage the following risks:
1.  **Growth Targets:** The retail lending division will see a ~2% drop in funded volume. Goal metrics for origination teams may need to be restated to emphasize *risk-adjusted return* rather than pure volume.
2.  **Adverse Selection:** If we tighten credit at the bottom, we must ensure our pricing for Grades A-C remains competitive, otherwise we risk losing prime borrowers to competitors while retaining only the middle-tier risk.

**Next Steps:**
*   Review the interactive [Executive Dashboard](http://localhost:8501) to explore the Segment Drill-Downs.
*   Draft the technical requirements to update the automated underwriting logic.
