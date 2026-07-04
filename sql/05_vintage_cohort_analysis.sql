-- Business Question: Default rate by issue-quarter (vintage analysis)
-- Finding: Default rates can fluctuate by vintage due to changing underwriting standards or macroeconomic factors.
WITH quarters AS (
    SELECT
        EXTRACT(YEAR FROM issue_date) AS issue_year,
        EXTRACT(QUARTER FROM issue_date) AS issue_quarter,
        loan_status
    FROM loans
    WHERE loan_status IN ('Fully Paid', 'Charged Off', 'Default')
      AND issue_date IS NOT NULL
)
SELECT
    issue_year,
    issue_quarter,
    COUNT(*) AS total_loans,
    ROUND(SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
FROM quarters
GROUP BY issue_year, issue_quarter
ORDER BY issue_year, issue_quarter;
