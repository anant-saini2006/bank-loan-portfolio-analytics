-- Business Question: Which letter grades carry the most default risk?
-- Finding: Grade G has the highest default rate, risk strictly increases as grade worsens from A to G.
SELECT
    grade,
    COUNT(*) AS total_loans,
    SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) AS default_count,
    ROUND(SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
FROM loans
WHERE loan_status IN ('Fully Paid', 'Charged Off', 'Default')
  AND grade IS NOT NULL
GROUP BY grade
ORDER BY grade;
