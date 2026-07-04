# Entity-Relationship Diagram — Bank Loan Portfolio

## Schema Design Rationale

The raw Lending Club CSV is a single flat file with ~150 columns per loan. We normalize into **3 tables** to:

1. **Separate concerns**: borrower identity vs. credit bureau data vs. loan terms
2. **Demonstrate real schema design** (interviewers notice the difference between "I loaded a CSV" and "I designed a schema")
3. **Enable efficient queries** — each table has its own indexes and can be queried independently

## ER Diagram

```mermaid
erDiagram
    BORROWERS {
        int borrower_id PK
        numeric annual_income
        varchar employment_length
        varchar employment_title
        varchar home_ownership
        varchar verification_status
        numeric dti
        varchar state
        varchar zip_code
    }

    CREDIT_PROFILE {
        int credit_profile_id PK
        int borrower_id FK
        int fico_range_low
        int fico_range_high
        date earliest_credit_line
        int open_accounts
        int total_accounts
        int delinq_2yrs
        int inq_last_6mths
        int pub_rec
        numeric revol_balance
        numeric revol_util
    }

    LOANS {
        int loan_id PK
        int borrower_id FK
        numeric loan_amount
        numeric funded_amount
        varchar term
        numeric interest_rate
        numeric installment
        char grade
        varchar sub_grade
        date issue_date
        date last_payment_date
        varchar loan_status
        varchar purpose
        numeric total_payment
        numeric total_principal_received
        numeric total_interest_received
        numeric recoveries
        numeric collection_recovery_fee
        numeric last_payment_amount
    }

    BORROWERS ||--o{ LOANS : "has"
    BORROWERS ||--|| CREDIT_PROFILE : "has"
```

## Relationships

| Relationship | Type | Description |
|---|---|---|
| `borrowers` → `loans` | One-to-Many | A borrower can have multiple loans |
| `borrowers` → `credit_profile` | One-to-One | Each borrower has one credit profile snapshot |

## Index Strategy

| Table | Indexed Column(s) | Reason |
|---|---|---|
| `loans` | `loan_status` | Default rate calculations (every analysis query filters/groups by status) |
| `loans` | `grade` | Risk segmentation — the primary analysis dimension |
| `loans` | `issue_date` | Vintage/cohort analysis — grouping by time period |
| `loans` | `purpose` | Segment drill-downs by loan purpose |
| `loans` | `borrower_id` | Join performance to borrowers/credit_profile |
| `borrowers` | `state` | Geographic risk analysis |
| `borrowers` | `home_ownership` | Segment analysis by housing status |
| `credit_profile` | `borrower_id` | Join performance back to borrowers |

## Data Flow

```mermaid
flowchart LR
    A["📁 Raw CSV\n(Lending Club)"] --> B["🐍 etl_load.py\n(Python ETL)"]
    B --> C["📋 schema.sql\n(DDL)"]
    C --> D["🐘 PostgreSQL"]
    D --> E["borrowers"]
    D --> F["credit_profile"]
    D --> G["loans"]

    style A fill:#f9f,stroke:#333
    style D fill:#336791,stroke:#333,color:#fff
    style E fill:#4CAF50,stroke:#333,color:#fff
    style F fill:#4CAF50,stroke:#333,color:#fff
    style G fill:#4CAF50,stroke:#333,color:#fff
```
