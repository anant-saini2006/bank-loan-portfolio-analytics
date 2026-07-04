-- Business Question: Geographic distribution of risk?
-- Finding: Some states have marginally higher default rates, but volume varies heavily.
SELECT
    b.state,
    COUNT(*) AS total_loans,
    ROUND(SUM(CASE WHEN l.loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
WHERE l.loan_status IN ('Fully Paid', 'Charged Off', 'Default')
  AND b.state IS NOT NULL
GROUP BY b.state
HAVING COUNT(*) > 1000
ORDER BY default_rate_pct DESC
LIMIT 10;
