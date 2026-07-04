-- Business Question: How does default risk compare between 36-month and 60-month terms?
-- Finding: 60-month term loans generally carry significantly higher default rates than 36-month terms.
SELECT
    term,
    COUNT(*) AS total_loans,
    ROUND(SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
FROM loans
WHERE loan_status IN ('Fully Paid', 'Charged Off', 'Default')
  AND term IS NOT NULL
GROUP BY term
ORDER BY term;
