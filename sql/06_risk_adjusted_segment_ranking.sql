-- Business Question: Which segments (grade + term) offer the most risk-adjusted volume?
-- Finding: 36-month B and C grade loans balance volume and moderate default risk.
WITH segment_metrics AS (
    SELECT
        grade,
        term,
        COUNT(*) AS total_loans,
        SUM(funded_amount) AS total_funded,
        SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS default_rate
    FROM loans
    WHERE loan_status IN ('Fully Paid', 'Charged Off', 'Default')
      AND grade IS NOT NULL
    GROUP BY grade, term
)
SELECT
    grade,
    term,
    total_loans,
    total_funded,
    ROUND(default_rate * 100, 2) AS default_rate_pct,
    -- Rank by risk-adjusted volume: total_funded * (1 - default_rate)
    RANK() OVER (ORDER BY total_funded * (1 - default_rate) DESC) as risk_adj_volume_rank
FROM segment_metrics
ORDER BY risk_adj_volume_rank;
