-- Business Question: What are the sub-grade default patterns within a specific grade?
-- Finding: Even within a single grade like C, default risk strictly increases as you move from C1 to C5.
SELECT
    grade,
    sub_grade,
    COUNT(*) AS total_loans,
    ROUND(SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
FROM loans
WHERE loan_status IN ('Fully Paid', 'Charged Off', 'Default')
  AND grade IS NOT NULL
  AND sub_grade IS NOT NULL
GROUP BY grade, sub_grade
ORDER BY grade, sub_grade;
