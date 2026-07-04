-- Business Question: What are the portfolio-level summary metrics?
-- Finding: Gives a high-level view of total exposure, average rate, and aggregate charge-off rate.
SELECT
    COUNT(*) AS total_loans,
    SUM(funded_amount) AS total_funded_amount,
    ROUND(AVG(interest_rate) * 100, 2) AS weighted_avg_interest_rate_pct,
    ROUND(SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / 
          NULLIF(SUM(CASE WHEN loan_status IN ('Fully Paid', 'Charged Off', 'Default') THEN 1 ELSE 0 END), 0), 2) AS overall_charge_off_rate_pct
FROM loans;
