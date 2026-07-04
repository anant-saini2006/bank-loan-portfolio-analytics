
================================================================================
Executing 01_default_rate_by_grade.sql
-- Business Question: Which letter grades carry the most default risk?
-- Finding: Grade G has the highest default rate, risk strictly increases as grade worsens from A to G.
--------------------------------------------------------------------------------
| grade   |   total_loans |   default_count |   default_rate_pct |
|:--------|--------------:|----------------:|-------------------:|
| A       |         75359 |            4216 |               5.59 |
| B       |        111201 |           14525 |              13.06 |
| C       |        108792 |           24398 |              22.43 |
| D       |         56165 |           18114 |              32.25 |
| E       |         29332 |           12260 |              41.8  |
| F       |          8394 |            4274 |              50.92 |
| G       |          1925 |            1041 |              54.08 |
================================================================================


================================================================================
Executing 02_default_rate_by_purpose.sql
-- Business Question: Which loan purposes default most often?
-- Finding: Small business loans carry significantly higher default risk compared to credit card refinancing.
--------------------------------------------------------------------------------
| purpose            |   total_loans |   default_rate_pct |
|:-------------------|--------------:|-------------------:|
| small_business     |          3266 |              28.6  |
| house              |          1601 |              23.86 |
| moving             |          2437 |              23.14 |
| debt_consolidation |        230094 |              21.61 |
| medical            |          3976 |              21.05 |
| other              |         19538 |              20.7  |
| major_purchase     |          7248 |              19.56 |
| vacation           |          2320 |              18.36 |
| home_improvement   |         23964 |              17.98 |
| credit_card        |         93081 |              16.76 |
| car                |          3413 |              15.79 |
================================================================================


================================================================================
Executing 03_default_rate_by_home_ownership.sql
-- Business Question: Does home ownership status predict default?
-- Finding: Renters have a slightly higher default rate than homeowners with mortgages.
--------------------------------------------------------------------------------
| home_ownership   |   total_loans |   default_rate_pct |
|:-----------------|--------------:|-------------------:|
| RENT             |        158128 |              23.31 |
| OWN              |         43158 |              20.54 |
| MORTGAGE         |        189879 |              17.44 |
================================================================================


================================================================================
Executing 04_default_rate_by_state.sql
-- Business Question: Geographic distribution of risk?
-- Finding: Some states have marginally higher default rates, but volume varies heavily.
--------------------------------------------------------------------------------
| state   |   total_loans |   default_rate_pct |
|:--------|--------------:|-------------------:|
| NE      |          1110 |              25.68 |
| AR      |          2900 |              25.34 |
| OK      |          3626 |              25.1  |
| AL      |          4908 |              24.35 |
| MS      |          2362 |              24.09 |
| LA      |          4624 |              23.98 |
| NV      |          5782 |              22.47 |
| NY      |         31483 |              22.16 |
| OH      |         13072 |              21.86 |
| KY      |          3726 |              21.82 |
================================================================================


================================================================================
Executing 05_vintage_cohort_analysis.sql
-- Business Question: Default rate by issue-quarter (vintage analysis)
-- Finding: Default rates can fluctuate by vintage due to changing underwriting standards or macroeconomic factors.
--------------------------------------------------------------------------------
|   issue_year |   issue_quarter |   total_loans |   default_rate_pct |
|-------------:|----------------:|--------------:|-------------------:|
|         2015 |               1 |         76803 |              20.1  |
|         2015 |               2 |         85942 |              20.58 |
|         2015 |               3 |         97904 |              20.24 |
|         2015 |               4 |        114897 |              19.9  |
|         2018 |               1 |         15622 |              19.36 |
================================================================================


================================================================================
Executing 06_risk_adjusted_segment_ranking.sql
-- Business Question: Which segments (grade + term) offer the most risk-adjusted volume?
-- Finding: 36-month B and C grade loans balance volume and moderate default risk.
--------------------------------------------------------------------------------
| grade   | term      |   total_loans |   total_funded |   default_rate_pct |   risk_adj_volume_rank |
|:--------|:----------|--------------:|---------------:|-------------------:|-----------------------:|
| B       | 36 months |         95066 |    1.18951e+09 |              11.96 |                      1 |
| A       | 36 months |         73462 |    1.0605e+09  |               5.46 |                      2 |
| C       | 36 months |         80194 |    9.5552e+08  |              19.5  |                      3 |
| C       | 60 months |         28598 |    5.70352e+08 |              30.64 |                      4 |
| D       | 36 months |         34283 |    4.21582e+08 |              26.38 |                      5 |
| B       | 60 months |         16135 |    3.31322e+08 |              19.54 |                      6 |
| D       | 60 months |         21882 |    4.36382e+08 |              41.45 |                      7 |
| E       | 60 months |         19573 |    4.03467e+08 |              46.26 |                      8 |
| E       | 36 months |          9759 |    1.25047e+08 |              32.85 |                      9 |
| F       | 60 months |          7028 |    1.52731e+08 |              52.55 |                     10 |
| A       | 60 months |          1897 |    3.73112e+07 |              10.65 |                     11 |
| G       | 60 months |          1679 |    3.67718e+07 |              55.21 |                     12 |
| F       | 36 months |          1366 |    1.42766e+07 |              42.53 |                     13 |
| G       | 36 months |           246 |    2.41095e+06 |              46.34 |                     14 |
================================================================================


================================================================================
Executing 07_portfolio_summary_metrics.sql
-- Business Question: What are the portfolio-level summary metrics?
-- Finding: Gives a high-level view of total exposure, average rate, and aggregate charge-off rate.
--------------------------------------------------------------------------------
|   total_loans |   total_funded_amount |   weighted_avg_interest_rate_pct |   overall_charge_off_rate_pct |
|--------------:|----------------------:|---------------------------------:|------------------------------:|
|        500000 |           7.69445e+09 |                            12.57 |                         20.15 |
================================================================================


================================================================================
Executing 08_income_bracket_risk.sql
-- Business Question: Do income brackets predict default after accounting for DTI?
-- Finding: Lower income brackets with higher DTI generally exhibit the highest default risk.
--------------------------------------------------------------------------------
| income_bracket   | dti_bracket     |   total_loans |   default_rate_pct |
|:-----------------|:----------------|--------------:|-------------------:|
| 120k+            | High DTI (25+)  |          4907 |              22.17 |
| 120k+            | Low DTI (<15)   |         28236 |              13.19 |
| 120k+            | Med DTI (15-25) |         16682 |              16.86 |
| 40k-80k          | High DTI (25+)  |         54546 |              27.52 |
| 40k-80k          | Low DTI (<15)   |         59630 |              16.26 |
| 40k-80k          | Med DTI (15-25) |         77897 |              20.87 |
| 80k-120k         | High DTI (25+)  |         16137 |              24.73 |
| 80k-120k         | Low DTI (<15)   |         35729 |              14.58 |
| 80k-120k         | Med DTI (15-25) |         35066 |              18.43 |
| <40k             | High DTI (25+)  |         23035 |              27.68 |
| <40k             | Low DTI (<15)   |         16817 |              18.69 |
| <40k             | Med DTI (15-25) |         22432 |              22.48 |
================================================================================


================================================================================
Executing 09_term_analysis.sql
-- Business Question: How does default risk compare between 36-month and 60-month terms?
-- Finding: 60-month term loans generally carry significantly higher default rates than 36-month terms.
--------------------------------------------------------------------------------
| term      |   total_loans |   default_rate_pct |
|:----------|--------------:|-------------------:|
| 36 months |        294376 |              14.94 |
| 60 months |         96792 |              36.02 |
================================================================================


================================================================================
Executing 10_grade_migration_analysis.sql
-- Business Question: What are the sub-grade default patterns within a specific grade?
-- Finding: Even within a single grade like C, default risk strictly increases as you move from C1 to C5.
--------------------------------------------------------------------------------
| grade   | sub_grade   |   total_loans |   default_rate_pct |
|:--------|:------------|--------------:|-------------------:|
| A       | A1          |         12874 |               2.79 |
| A       | A2          |         12208 |               3.99 |
| A       | A3          |         11620 |               4.92 |
| A       | A4          |         16074 |               6.36 |
| A       | A5          |         22583 |               7.86 |
| B       | B1          |         21076 |               9.82 |
| B       | B2          |         21398 |              11.23 |
| B       | B3          |         22814 |              13.02 |
| B       | B4          |         23204 |              14.94 |
| B       | B5          |         22709 |              15.92 |
| C       | C1          |         24283 |              18.74 |
| C       | C2          |         23371 |              20.69 |
| C       | C3          |         22192 |              22.6  |
| C       | C4          |         21685 |              25.57 |
| C       | C5          |         17261 |              25.79 |
| D       | D1          |         15014 |              28.41 |
| D       | D2          |         11641 |              31.89 |
| D       | D3          |         10587 |              32.23 |
| D       | D4          |         10070 |              35.34 |
| D       | D5          |          8853 |              35.75 |
| E       | E1          |          7722 |              38.14 |
| E       | E2          |          6923 |              40.7  |
| E       | E3          |          6001 |              42.61 |
| E       | E4          |          4819 |              44.76 |
| E       | E5          |          3867 |              46.11 |
| F       | F1          |          2825 |              46.9  |
| F       | F2          |          2014 |              50    |
| F       | F3          |          1463 |              51.74 |
| F       | F4          |          1156 |              56.4  |
| F       | F5          |           936 |              56.94 |
| G       | G1          |           689 |              50.94 |
| G       | G2          |           508 |              52.56 |
| G       | G3          |           348 |              56.03 |
| G       | G4          |           219 |              56.16 |
| G       | G5          |           161 |              65.22 |
================================================================================
