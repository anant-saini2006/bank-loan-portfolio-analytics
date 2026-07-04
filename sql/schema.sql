-- =============================================================================
-- Bank Loan Portfolio — Normalized PostgreSQL Schema
-- =============================================================================
-- Design decision: 3 normalized tables instead of 1 flat table.
-- Why? (1) Demonstrates real schema design for interviews, (2) separates
-- borrower identity from credit history from loan terms, (3) enables
-- efficient queries on each domain independently.
--
-- Run this file first to create the schema, then use etl_load.py to populate.
-- Re-running is safe: DROP IF EXISTS makes it idempotent.
-- =============================================================================

-- Drop in reverse dependency order to avoid FK conflicts
DROP TABLE IF EXISTS loans CASCADE;
DROP TABLE IF EXISTS credit_profile CASCADE;
DROP TABLE IF EXISTS borrowers CASCADE;

-- =============================================================================
-- Table 1: BORROWERS
-- Who is the borrower? Demographics and employment.
-- One row per unique borrower in the dataset.
-- =============================================================================
CREATE TABLE borrowers (
    borrower_id     SERIAL PRIMARY KEY,

    -- Income & employment
    annual_income       NUMERIC(12,2),      -- Self-reported annual income
    employment_length   VARCHAR(20),        -- e.g., '10+ years', '< 1 year'
    employment_title    VARCHAR(200),       -- Job title (free text, high cardinality)

    -- Housing
    home_ownership      VARCHAR(20),        -- RENT, OWN, MORTGAGE, OTHER

    -- Verification
    verification_status VARCHAR(30),        -- Not Verified, Source Verified, Verified

    -- Debt profile
    dti                 NUMERIC(8,4),       -- Debt-to-income ratio (monthly debt / income)

    -- Geography
    state               VARCHAR(5),         -- US state (2-letter code)
    zip_code            VARCHAR(10)         -- First 3 digits only (Lending Club masks the rest)
);

-- =============================================================================
-- Table 2: CREDIT_PROFILE
-- What does the borrower's credit history look like?
-- One row per borrower. Separated from borrowers because these are
-- bureau-sourced fields (external data) vs. self-reported fields above.
-- =============================================================================
CREATE TABLE credit_profile (
    credit_profile_id   SERIAL PRIMARY KEY,
    borrower_id         INT NOT NULL REFERENCES borrowers(borrower_id),

    -- FICO score range at origination
    fico_range_low      INT,
    fico_range_high     INT,

    -- Credit history depth
    earliest_credit_line DATE,              -- Date of borrower's first credit account

    -- Account counts
    open_accounts       INT,                -- Number of open credit lines
    total_accounts      INT,                -- Total number of credit lines (open + closed)

    -- Delinquency history
    delinq_2yrs         INT,                -- Number of 30+ day delinquencies in past 2 years
    inq_last_6mths      INT,                -- Number of credit inquiries in past 6 months
    pub_rec             INT,                -- Number of derogatory public records

    -- Revolving credit usage
    revol_balance       NUMERIC(12,2),      -- Total revolving balance
    revol_util          NUMERIC(8,4)        -- Revolving utilization rate (balance / limit)
);

-- =============================================================================
-- Table 3: LOANS
-- The loan itself — terms, status, and payment outcomes.
-- One row per loan. This is the primary analysis table.
-- =============================================================================
CREATE TABLE loans (
    loan_id             SERIAL PRIMARY KEY,
    borrower_id         INT NOT NULL REFERENCES borrowers(borrower_id),

    -- Loan terms
    loan_amount         NUMERIC(12,2),      -- Amount borrower requested
    funded_amount       NUMERIC(12,2),      -- Amount actually funded
    term                VARCHAR(20),        -- '36 months' or '60 months'
    interest_rate       NUMERIC(8,4),       -- Annual interest rate (decimal, e.g., 0.1299)
    installment         NUMERIC(10,2),      -- Monthly payment amount
    grade               VARCHAR(2),            -- A through G (Lending Club risk grade)
    sub_grade           VARCHAR(3),         -- A1–G5 (finer risk grade)

    -- Dates
    issue_date          DATE,               -- When the loan was funded
    last_payment_date   DATE,               -- Date of last payment received

    -- Status & outcome
    loan_status         VARCHAR(30),        -- Current, Fully Paid, Charged Off, Default, etc.
    purpose             VARCHAR(50),        -- debt_consolidation, credit_card, home_improvement, etc.

    -- Payment outcomes (cumulative over life of loan)
    total_payment           NUMERIC(12,2),  -- Total amount received from borrower
    total_principal_received NUMERIC(12,2), -- Principal portion of payments received
    total_interest_received  NUMERIC(12,2), -- Interest portion of payments received
    recoveries              NUMERIC(12,2),  -- Amount recovered after charge-off
    collection_recovery_fee NUMERIC(12,2),  -- Fees on recovery collections
    last_payment_amount     NUMERIC(12,2)   -- Amount of last payment
);

-- =============================================================================
-- INDEXES
-- These target the columns we'll filter, join, and group by most in analysis.
-- Why these columns? They're the primary dimensions in our SQL queries:
-- loan_status (default rate calculations), grade (risk segmentation),
-- issue_date (vintage/cohort analysis), state (geographic analysis).
-- =============================================================================
CREATE INDEX idx_loans_loan_status    ON loans(loan_status);
CREATE INDEX idx_loans_grade          ON loans(grade);
CREATE INDEX idx_loans_issue_date     ON loans(issue_date);
CREATE INDEX idx_loans_purpose        ON loans(purpose);
CREATE INDEX idx_loans_borrower_id    ON loans(borrower_id);
CREATE INDEX idx_borrowers_state      ON borrowers(state);
CREATE INDEX idx_borrowers_home_own   ON borrowers(home_ownership);
CREATE INDEX idx_credit_borrower_id   ON credit_profile(borrower_id);

-- =============================================================================
-- VERIFY: After running etl_load.py, check row counts with:
--   SELECT 'borrowers' AS tbl, COUNT(*) FROM borrowers
--   UNION ALL SELECT 'credit_profile', COUNT(*) FROM credit_profile
--   UNION ALL SELECT 'loans', COUNT(*) FROM loans;
-- =============================================================================
