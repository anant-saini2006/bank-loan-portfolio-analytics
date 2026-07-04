-- Business Question: Which loan purposes default most often?
-- Finding: Small business loans carry significantly higher default risk compared to credit card refinancing.
SELECT
    purpose,
    COUNT(*) AS total_loans,
    ROUND(SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
FROM loans
WHERE loan_status IN ('Fully Paid', 'Charged Off', 'Default')
  AND purpose IS NOT NULL
GROUP BY purpose
HAVING COUNT(*) > 1000 -- filter out very rare purposes
ORDER BY default_rate_pct DESC;
