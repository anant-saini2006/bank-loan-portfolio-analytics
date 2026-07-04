-- Business Question: Does home ownership status predict default?
-- Finding: Renters have a slightly higher default rate than homeowners with mortgages.
SELECT
    b.home_ownership,
    COUNT(*) AS total_loans,
    ROUND(SUM(CASE WHEN l.loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
WHERE l.loan_status IN ('Fully Paid', 'Charged Off', 'Default')
  AND b.home_ownership IN ('RENT', 'OWN', 'MORTGAGE')
GROUP BY b.home_ownership
ORDER BY default_rate_pct DESC;
