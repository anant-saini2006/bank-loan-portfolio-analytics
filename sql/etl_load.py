"""
Bank Loan Portfolio — ETL Load Script
======================================
Loads the raw Lending Club CSV into a normalized PostgreSQL database.

Design decisions:
- Idempotent: re-running this script drops and recreates all tables via schema.sql,
  then reloads from CSV. Safe to run repeatedly during development.
- Chunked reading: uses pandas chunksize to handle multi-GB files without
  blowing up memory. Each chunk is cleaned and inserted.
- Column mapping: auto-detects common Lending Club column name variants
  (the Kaggle dataset has slightly different names across versions).

Usage:
    python sql/etl_load.py

Prerequisites:
    - Raw CSV in ./data/raw/ (the script finds the first .csv file)
    - .env file with DATABASE_URL=postgresql://user:pass@host:port/dbname
"""

import os
import sys
import glob
import time
from pathlib import Path

import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from dotenv import load_dotenv


# =============================================================================
# CONFIGURATION
# =============================================================================

# Load environment variables
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
SCHEMA_FILE = PROJECT_ROOT / "sql" / "schema.sql"

# Chunk size for reading large CSVs — 10k rows at a time.
# Smaller than ideal for local Postgres, but Neon's free tier has connection
# limits and we use executemany (not multi-row INSERT), so 10k is safer.
CHUNK_SIZE = 10_000

# Sub-batch size for to_sql inserts. We don't use method='multi' because
# Postgres has a 65535 parameter limit and 10k rows × 18 cols = 180k params.
# Instead we use the default executemany approach, which is reliable.
INSERT_CHUNKSIZE = 1000

# Maximum rows to load. Neon's free tier has a 512 MB storage limit.
# The full dataset (2.26M loans × 3 tables + indexes) exceeds that.
# 500k loans is still very impressive for a portfolio project and provides
# ample data for statistically significant analysis across all segments.
# Set to None to load everything (requires larger Postgres instance).
MAX_ROWS = 500_000


# =============================================================================
# COLUMN NAME MAPPING
# =============================================================================
# The Lending Club dataset exists in several Kaggle versions with slightly
# different column names. This mapping normalizes them all to a single
# internal naming convention. Keys are our target names, values are lists
# of possible source names to look for (case-insensitive).

COLUMN_ALIASES = {
    # Borrower fields
    "annual_income":        ["annual_inc", "annual_income"],
    "employment_length":    ["emp_length", "employment_length"],
    "employment_title":     ["emp_title", "employment_title", "job_title"],
    "home_ownership":       ["home_ownership"],
    "verification_status":  ["verification_status"],
    "dti":                  ["dti"],
    "state":                ["addr_state", "state"],
    "zip_code":             ["zip_code"],

    # Credit profile fields
    "fico_range_low":       ["fico_range_low", "fico_low"],
    "fico_range_high":      ["fico_range_high", "fico_high"],
    "earliest_credit_line": ["earliest_cr_line", "earliest_credit_line"],
    "open_accounts":        ["open_acc", "open_accounts"],
    "total_accounts":       ["total_acc", "total_accounts"],
    "delinq_2yrs":          ["delinq_2yrs"],
    "inq_last_6mths":       ["inq_last_6mths", "inq_last_6months"],
    "pub_rec":              ["pub_rec"],
    "revol_balance":        ["revol_bal", "revol_balance"],
    "revol_util":           ["revol_util"],

    # Loan fields
    "loan_amount":          ["loan_amnt", "loan_amount"],
    "funded_amount":        ["funded_amnt", "funded_amount"],
    "term":                 ["term"],
    "interest_rate":        ["int_rate", "interest_rate"],
    "installment":          ["installment"],
    "grade":                ["grade"],
    "sub_grade":            ["sub_grade"],
    "issue_date":           ["issue_d", "issue_date"],
    "last_payment_date":    ["last_pymnt_d", "last_payment_date"],
    "loan_status":          ["loan_status"],
    "purpose":              ["purpose"],
    "total_payment":        ["total_pymnt", "total_payment"],
    "total_principal_received": ["total_rec_prncp", "total_principal_received"],
    "total_interest_received":  ["total_rec_int", "total_interest_received"],
    "recoveries":           ["recoveries"],
    "collection_recovery_fee": ["collection_recovery_fee"],
    "last_payment_amount":  ["last_pymnt_amnt", "last_payment_amount"],
}


def resolve_columns(df_columns):
    """
    Maps actual CSV column names to our standardized names.
    Returns a dict of {original_col: standardized_name} for renaming.
    Also returns a list of any target fields not found in the CSV.
    """
    df_cols_lower = {c.strip().lower(): c for c in df_columns}
    rename_map = {}
    missing = []

    for target, aliases in COLUMN_ALIASES.items():
        found = False
        for alias in aliases:
            if alias.lower() in df_cols_lower:
                rename_map[df_cols_lower[alias.lower()]] = target
                found = True
                break
        if not found:
            missing.append(target)

    return rename_map, missing


# =============================================================================
# DATA CLEANING FUNCTIONS
# =============================================================================

def clean_interest_rate(series):
    """
    Lending Club stores interest rate as a string like '13.99%' in some versions
    and as a float 13.99 in others. Normalize to decimal (0.1399).
    """
    if series.dtype == object:
        # Strip '%' and convert to decimal
        return pd.to_numeric(
            series.astype(str).str.replace("%", "", regex=False).str.strip(),
            errors="coerce"
        ) / 100.0
    else:
        # Already numeric — check if it's in percentage form (>1) or decimal (<1)
        median_val = series.median()
        if median_val > 1:
            return series / 100.0
        return series


def clean_revol_util(series):
    """Same logic as interest rate — may be stored as '45.2%' or 45.2 or 0.452."""
    if series.dtype == object:
        return pd.to_numeric(
            series.astype(str).str.replace("%", "", regex=False).str.strip(),
            errors="coerce"
        ) / 100.0
    else:
        median_val = series.median()
        if median_val > 1:
            return series / 100.0
        return series


def parse_date_column(series):
    """
    Lending Club dates come in various formats: 'Dec-2011', '2011-12-01', etc.
    Try multiple parsers.
    """
    # First try standard ISO parsing
    # Try the common Lending Club 'Mon-YYYY' format first
    result = pd.to_datetime(series, format="%b-%Y", errors="coerce")

    # If too many NaTs, fall back to general parsing
    nat_ratio = result.isna().sum() / max(len(result), 1)
    if nat_ratio > 0.5:
        result = pd.to_datetime(series, errors="coerce", format="mixed")

    return result


def clean_term(series):
    """Normalize term to just the string, stripped of whitespace."""
    return series.astype(str).str.strip()


def clean_chunk(chunk, rename_map):
    """
    Apply all cleaning transformations to a single chunk of data.
    Returns the chunk with standardized column names and clean values.
    """
    # Rename columns to standardized names
    chunk = chunk.rename(columns=rename_map)

    # Only keep columns we actually mapped
    target_cols = [c for c in COLUMN_ALIASES.keys() if c in chunk.columns]
    chunk = chunk[target_cols].copy()

    # --- Clean specific columns ---

    # Interest rate: normalize to decimal
    if "interest_rate" in chunk.columns:
        chunk["interest_rate"] = clean_interest_rate(chunk["interest_rate"])

    # Revolving utilization: normalize to decimal
    if "revol_util" in chunk.columns:
        chunk["revol_util"] = clean_revol_util(chunk["revol_util"])

    # Dates
    for date_col in ["issue_date", "last_payment_date", "earliest_credit_line"]:
        if date_col in chunk.columns:
            chunk[date_col] = parse_date_column(chunk[date_col])

    # Term: clean whitespace
    if "term" in chunk.columns:
        chunk["term"] = clean_term(chunk["term"])

    # Employment length: standardize
    if "employment_length" in chunk.columns:
        chunk["employment_length"] = (
            chunk["employment_length"]
            .astype(str)
            .str.strip()
            .replace("nan", None)
        )

    # Home ownership: uppercase for consistency
    if "home_ownership" in chunk.columns:
        chunk["home_ownership"] = chunk["home_ownership"].astype(str).str.upper().str.strip()
        chunk.loc[chunk["home_ownership"].isin(["NAN", "NONE", ""]), "home_ownership"] = None

    # State: uppercase
    if "state" in chunk.columns:
        chunk["state"] = chunk["state"].astype(str).str.upper().str.strip()
        chunk.loc[chunk["state"].isin(["NAN", "NONE", ""]), "state"] = None

    # Verification status: clean nan strings
    if "verification_status" in chunk.columns:
        chunk.loc[chunk["verification_status"].astype(str).str.lower().isin(["nan", "none", ""]), "verification_status"] = None

    # Zip code: clean nan strings
    if "zip_code" in chunk.columns:
        chunk.loc[chunk["zip_code"].astype(str).str.lower().isin(["nan", "none", ""]), "zip_code"] = None

    # Employment title: clean nan strings
    if "employment_title" in chunk.columns:
        chunk.loc[chunk["employment_title"].astype(str).str.lower().isin(["nan", "none", ""]), "employment_title"] = None

    # Grade: uppercase single char, replace 'nan'/'NAN' with None
    if "grade" in chunk.columns:
        chunk["grade"] = chunk["grade"].astype(str).str.upper().str.strip()
        chunk.loc[chunk["grade"].isin(["NAN", "NONE", ""]), "grade"] = None

    # Sub grade: uppercase, replace 'nan' with None
    if "sub_grade" in chunk.columns:
        chunk["sub_grade"] = chunk["sub_grade"].astype(str).str.upper().str.strip()
        chunk.loc[chunk["sub_grade"].isin(["NAN", "NONE", ""]), "sub_grade"] = None

    # Loan status: strip whitespace, replace 'nan' with None
    if "loan_status" in chunk.columns:
        chunk["loan_status"] = chunk["loan_status"].astype(str).str.strip()
        chunk.loc[chunk["loan_status"].isin(["nan", "None", ""]), "loan_status"] = None

    # Purpose: lowercase for consistency, replace 'nan' with None
    if "purpose" in chunk.columns:
        chunk["purpose"] = chunk["purpose"].astype(str).str.lower().str.strip()
        chunk.loc[chunk["purpose"].isin(["nan", "none", ""]), "purpose"] = None

    # Numeric columns: coerce to numeric, NaN for bad values
    numeric_cols = [
        "annual_income", "dti", "loan_amount", "funded_amount",
        "installment", "total_payment", "total_principal_received",
        "total_interest_received", "recoveries", "collection_recovery_fee",
        "last_payment_amount", "fico_range_low", "fico_range_high",
        "open_accounts", "total_accounts", "delinq_2yrs", "inq_last_6mths",
        "pub_rec", "revol_balance"
    ]
    for col in numeric_cols:
        if col in chunk.columns:
            chunk[col] = pd.to_numeric(chunk[col], errors="coerce")

    return chunk


# =============================================================================
# DATABASE OPERATIONS
# =============================================================================

def run_schema(engine):
    """Execute schema.sql to create/recreate all tables."""
    print(f"📋 Running schema from {SCHEMA_FILE}...")
    schema_sql = SCHEMA_FILE.read_text()

    # First, drop existing tables to free space
    print("   Dropping existing tables...")
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS loans CASCADE"))
        conn.execute(text("DROP TABLE IF EXISTS credit_profile CASCADE"))
        conn.execute(text("DROP TABLE IF EXISTS borrowers CASCADE"))

    # Force Postgres to reclaim disk space (critical for Neon's free tier)
    print("   Reclaiming disk space (VACUUM FULL)...")
    # VACUUM FULL cannot run inside a transaction block
    raw_conn = engine.raw_connection()
    try:
        raw_conn.set_session(autocommit=True)
        cursor = raw_conn.cursor()
        cursor.execute("VACUUM FULL")
        cursor.close()
    finally:
        raw_conn.close()
    print("   ✅ Disk space reclaimed.")

    # Now parse and execute the CREATE TABLE + INDEX statements
    # (skip the DROP statements since we already handled them above)
    lines = []
    for line in schema_sql.splitlines():
        stripped = line.strip()
        if stripped.startswith("--"):
            continue
        lines.append(line)

    joined = "\n".join(lines)
    statements = [s.strip() for s in joined.split(";") if s.strip()]

    with engine.begin() as conn:
        for stmt in statements:
            # Skip DROP statements — already handled above
            if stmt and not stmt.upper().startswith("DROP"):
                conn.execute(text(stmt))

    print("   ✅ Schema created successfully.")


def insert_borrowers(chunk, engine):
    """Insert borrower records and return a mapping of row index -> borrower_id."""
    borrower_cols = [
        "annual_income", "employment_length", "employment_title",
        "home_ownership", "verification_status", "dti", "state", "zip_code"
    ]
    available = [c for c in borrower_cols if c in chunk.columns]
    borrowers_df = chunk[available].copy()

    borrowers_df.to_sql("borrowers", engine, if_exists="append", index=False, chunksize=INSERT_CHUNKSIZE)

    # Get the auto-generated borrower_ids for this batch
    with engine.connect() as conn:
        result = conn.execute(text(
            "SELECT borrower_id FROM borrowers ORDER BY borrower_id DESC LIMIT :n"
        ), {"n": len(borrowers_df)})
        ids = [row[0] for row in result.fetchall()]
        ids.reverse()  # They come back in DESC order

    return ids


def insert_credit_profiles(chunk, borrower_ids, engine):
    """Insert credit profile records linked to borrower_ids."""
    credit_cols = [
        "fico_range_low", "fico_range_high", "earliest_credit_line",
        "open_accounts", "total_accounts", "delinq_2yrs", "inq_last_6mths",
        "pub_rec", "revol_balance", "revol_util"
    ]
    available = [c for c in credit_cols if c in chunk.columns]
    credit_df = chunk[available].copy()
    credit_df["borrower_id"] = borrower_ids

    credit_df.to_sql("credit_profile", engine, if_exists="append", index=False, chunksize=INSERT_CHUNKSIZE)


def insert_loans(chunk, borrower_ids, engine):
    """Insert loan records linked to borrower_ids."""
    loan_cols = [
        "loan_amount", "funded_amount", "term", "interest_rate", "installment",
        "grade", "sub_grade", "issue_date", "last_payment_date", "loan_status",
        "purpose", "total_payment", "total_principal_received",
        "total_interest_received", "recoveries", "collection_recovery_fee",
        "last_payment_amount"
    ]
    available = [c for c in loan_cols if c in chunk.columns]
    loans_df = chunk[available].copy()
    loans_df["borrower_id"] = borrower_ids

    loans_df.to_sql("loans", engine, if_exists="append", index=False, chunksize=INSERT_CHUNKSIZE)


def show_row_counts(engine):
    """Print row counts for all tables — the Phase 1 verification step."""
    print("\n📊 Row counts:")
    print("-" * 35)
    with engine.connect() as conn:
        for table in ["borrowers", "credit_profile", "loans"]:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = result.scalar()
            print(f"   {table:20s} → {count:>10,} rows")
    print("-" * 35)


# =============================================================================
# MAIN ETL PIPELINE
# =============================================================================

def find_csv():
    """Find the first CSV file in the raw data directory."""
    csv_files = sorted(glob.glob(str(RAW_DATA_DIR / "*.csv")))
    if not csv_files:
        print(f"❌ No CSV files found in {RAW_DATA_DIR}")
        print("   Please download the Lending Club dataset from Kaggle and place it there.")
        print("   Search: wordsforthewise/lending-club")
        sys.exit(1)
    if len(csv_files) > 1:
        print(f"⚠️  Multiple CSVs found, using the first one: {csv_files[0]}")
    return csv_files[0]


def main():
    # -------------------------------------------------------------------------
    # 1. Validate prerequisites
    # -------------------------------------------------------------------------
    if not DATABASE_URL:
        print("❌ DATABASE_URL not found in .env file.")
        print("   Copy .env.example to .env and fill in your PostgreSQL connection string.")
        sys.exit(1)

    csv_path = find_csv()
    print(f"📁 Using CSV: {csv_path}")

    # -------------------------------------------------------------------------
    # 2. Preview the CSV to detect column names
    # -------------------------------------------------------------------------
    print("\n🔍 Inspecting CSV columns...")
    preview = pd.read_csv(csv_path, nrows=5, low_memory=False)
    print(f"   Found {len(preview.columns)} columns in CSV")

    rename_map, missing_cols = resolve_columns(preview.columns)
    print(f"   Mapped {len(rename_map)} columns to our schema")
    if missing_cols:
        print(f"   ⚠️  Missing columns (will be NULL): {missing_cols}")

    # -------------------------------------------------------------------------
    # 3. Create the database schema
    # -------------------------------------------------------------------------
    engine = create_engine(DATABASE_URL)

    # Test connection
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ Database connection successful.")
    except Exception as e:
        print(f"❌ Cannot connect to database: {e}")
        print("   Check your DATABASE_URL in .env")
        sys.exit(1)

    run_schema(engine)

    # -------------------------------------------------------------------------
    # 4. Load data in chunks
    # -------------------------------------------------------------------------
    limit_msg = f" (capped at {MAX_ROWS:,})" if MAX_ROWS else ""
    print(f"\n🔄 Loading data in chunks of {CHUNK_SIZE:,} rows{limit_msg}...")
    start_time = time.time()
    total_rows = 0

    reader = pd.read_csv(csv_path, chunksize=CHUNK_SIZE, low_memory=False)

    for i, raw_chunk in enumerate(reader):
        # Check if we've hit the row limit
        if MAX_ROWS and total_rows >= MAX_ROWS:
            print(f"\n⚡ Reached {MAX_ROWS:,} row limit (Neon free tier). Stopping.")
            break

        # Clean the chunk
        chunk = clean_chunk(raw_chunk, rename_map)

        # Skip chunks that are entirely empty after cleaning
        if chunk.empty:
            continue

        # Trim the chunk if it would exceed MAX_ROWS
        if MAX_ROWS and (total_rows + len(chunk)) > MAX_ROWS:
            remaining = MAX_ROWS - total_rows
            chunk = chunk.head(remaining)

        # Insert into all three tables
        borrower_ids = insert_borrowers(chunk, engine)
        insert_credit_profiles(chunk, borrower_ids, engine)
        insert_loans(chunk, borrower_ids, engine)

        total_rows += len(chunk)
        elapsed = time.time() - start_time
        rate = total_rows / elapsed if elapsed > 0 else 0
        print(f"   Chunk {i+1}: {total_rows:>10,} rows loaded ({rate:,.0f} rows/sec)")

    elapsed = time.time() - start_time
    print(f"\n✅ ETL complete! {total_rows:,} rows loaded in {elapsed:.1f} seconds.")

    # -------------------------------------------------------------------------
    # 5. Verify
    # -------------------------------------------------------------------------
    show_row_counts(engine)

    print("\n🎉 Phase 1 complete. Database is ready for SQL analysis.")


if __name__ == "__main__":
    main()
