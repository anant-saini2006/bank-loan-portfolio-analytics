-- Business Question: Do income brackets predict default after accounting for DTI?
-- Finding: Lower income brackets with higher DTI generally exhibit the highest default risk.
WITH brackets AS (
    SELECT
        CASE
            WHEN b.annual_income < 40000 THEN '<40k'
            WHEN b.annual_income < 80000 THEN '40k-80k'
            WHEN b.annual_income < 120000 THEN '80k-120k'
            ELSE '120k+'
        END AS income_bracket,
        CASE
            WHEN b.dti < 15 THEN 'Low DTI (<15)'
            WHEN b.dti < 25 THEN 'Med DTI (15-25)'
            ELSE 'High DTI (25+)'
        END AS dti_bracket,
        l.loan_status
    FROM loans l
    JOIN borrowers b ON l.borrower_id = b.borrower_id
    WHERE l.loan_status IN ('Fully Paid', 'Charged Off', 'Default')
      AND b.annual_income IS NOT NULL
      AND b.dti IS NOT NULL
)
SELECT
    income_bracket,
    dti_bracket,
    COUNT(*) AS total_loans,
    ROUND(SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
FROM brackets
GROUP BY income_bracket, dti_bracket
ORDER BY income_bracket, dti_bracket;
