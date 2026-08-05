<!-- PROJECT BANNER -->
<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:1a1a2e,100:0f3460&height=120&text=🏦%20Bank%20Loan%20Portfolio%20Analytics&fontSize=32&fontColor=e0e0e0&fontAlignY=50" width="100%" />
</div>

<div align="center">

<!-- BADGES -->
![Status](https://img.shields.io/badge/Status-Completed-success?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

**End-to-end analytics platform analyzing 500K+ bank loans to optimize underwriting policies and increase portfolio profitability by $78.1M.**

[Live Dashboard](#) · [Executive Memo](docs/executive_memo.md) · [Key Findings](#-key-insights) · [Dashboard Preview](#-dashboard)

</div>

---

## 📋 Table of Contents

- [Business Problem](#-business-problem)
- [Key Business Impact](#-key-business-impact)
- [Objectives](#-objectives)
- [Dataset](#-dataset)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Methodology](#-methodology)
- [KPIs Tracked](#-kpis-tracked)
- [Dashboard](#-dashboard)
- [Key Insights](#-key-insights)
- [Business Recommendations](#-business-recommendations)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Future Improvements](#-future-improvements)
- [License](#-license)
- [Contact](#-contact)

---

## 🎯 Business Problem

Retail banks struggle to balance **loan volume growth** with **credit risk exposure**. Without granular portfolio analytics, underwriting teams routinely approve high-risk loan segments that erode net portfolio profitability.

This project provides **executive-level visibility** into risk-return tradeoffs across loan grades, geographies, and vintage cohorts — enabling data-driven underwriting policy changes with quantified dollar impact.

---

## 🚀 Key Business Impact

<div align="center">

| Metric | Value |
|--------|-------|
| 💰 **Policy A Net Profit Increase** | **+$78.1 Million** |
| 📉 **Volume Sacrifice** | Only ~3% |
| ⚠️ **Grade F/G Default Rate** | >50% |
| 📊 **Loans Analyzed** | 500,000+ |

</div>

> Through statistical analysis and cohort tracking, we identified that **Grade F and G loans represent an asymmetric risk cliff**, defaulting at >50% rates. We designed and simulated **Policy A** (Halting F & G originations), which sacrifices just ~3% of volume but increases net portfolio profit by **$78.1 Million** by eliminating guaranteed credit losses.
>
> For the full strategic write-up, read the [Executive Memo](docs/executive_memo.md).

---

## 🎯 Objectives

- ✅ Build an ETL pipeline to load 500K+ loan records into a cloud data warehouse
- ✅ Perform segmented portfolio analysis across grades, states, and time periods
- ✅ Apply statistical tests (Chi-Square, ANOVA) to validate risk patterns
- ✅ Build vintage cohort analysis for early default detection
- ✅ Create a 4-page interactive executive dashboard with policy simulators
- ✅ Quantify dollar impact of proposed underwriting policy changes

---

## 📊 Dataset

| Property | Detail |
|----------|--------|
| **Source** | [Lending Club Dataset — Kaggle](https://www.kaggle.com/) |
| **Records** | 500,000+ loan records |
| **Features** | 35+ columns |
| **Time Period** | 2007–2020 |
| **Size** | ~120 MB |

<details>
<summary>📌 Key Columns (click to expand)</summary>

| Column | Type | Description |
|--------|------|-------------|
| `loan_amnt` | Float | Loan amount requested by borrower |
| `funded_amnt` | Float | Amount funded by investors |
| `grade` | String | Risk grade assigned (A–G) |
| `sub_grade` | String | Risk sub-grade (A1–G5) |
| `loan_status` | String | Current / Default / Fully Paid / Charged Off |
| `int_rate` | Float | Interest rate on the loan |
| `annual_inc` | Float | Borrower's annual income |
| `dti` | Float | Debt-to-income ratio |
| `addr_state` | String | Borrower's state |
| `issue_d` | Date | Loan issue date (for vintage analysis) |
| `total_pymnt` | Float | Total payments received |

</details>

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Database** | PostgreSQL (Neon) | Cloud data warehouse |
| **ETL** | Python, Pandas | Data ingestion & transformation |
| **Analysis** | SQL (10 analytical queries) | Portfolio segmentation & metrics |
| **Statistics** | SciPy, NumPy | Chi-Square, ANOVA, Cohort Analysis |
| **Visualization** | Streamlit, Plotly | Interactive executive dashboard |
| **Documentation** | Markdown | Executive memo & ER diagrams |
| **Version Control** | Git, GitHub | Source control |

---

## 🏗️ Architecture

```
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│                  │    │                  │    │                  │    │                  │
│  Raw Kaggle CSV  │───▶│  Neon PostgreSQL  │───▶│  SQL Analytics   │───▶│   Executive      │
│  (500K records)  │    │  (Cloud DB)      │    │  + Statistics    │    │   Dashboard      │
│                  │    │                  │    │                  │    │   (Streamlit)    │
└──────────────────┘    └──────────────────┘    └──────────────────┘    └──────────────────┘
        │                        │                       │                       │
    etl_load.py          10 SQL Scripts          SciPy/Pandas            Plotly + Simulator
```

---

## 📐 Methodology

### 1. Data Ingestion
- Chunked CSV loading into Neon PostgreSQL using Python
- Schema validation, type casting, and constraint enforcement

### 2. SQL Analytics (10 Analytical Queries)
- Portfolio overview metrics
- Grade-level segmentation
- Geographic distribution
- Time-series trend analysis
- Default rate calculations by segment

### 3. Statistical Modeling
- **Chi-Square Test** — Validated that default rates differ significantly across loan grades (p < 0.001)
- **ANOVA** — Tested income-level impact on default probability across segments
- **Vintage Cohort Analysis** — Tracked default curves by origination quarter to detect early warning signals

### 4. Policy Simulation
- Modeled 3 policy scenarios with projected revenue/loss tradeoffs
- **Policy A** (recommended): Halt Grade F & G originations → +$78.1M net profit

---

## 📏 KPIs Tracked

| KPI | Description | Value |
|-----|-------------|-------|
| **Default Rate** | Defaults / Total Loans | 14.2% |
| **Net Portfolio Profit** | Revenue − Credit Losses | Baseline: $XXM |
| **Grade F/G Default Rate** | Default rate for high-risk segments | >50% |
| **Policy A Impact** | Net profit increase from halting F/G | **+$78.1M** |
| **Volume Sacrifice** | Loans lost from policy change | ~3% |
| **Weighted Avg Interest Rate** | Portfolio-level rate | X.X% |

---

## 📊 Dashboard

> **Note:** Add your Streamlit dashboard screenshots below. Take screenshots of each page of your 4-page dashboard.

<!-- UNCOMMENT AND UPDATE PATHS AFTER ADDING SCREENSHOTS -->
<!--
<div align="center">
  <img src="docs/images/dashboard-overview.png" alt="Dashboard Overview" width="85%" />
  <br/>
  <em>Page 1 — Executive Overview: Portfolio Performance Summary</em>
</div>

<br/>

<div align="center">
  <img src="docs/images/dashboard-risk.png" alt="Risk Analysis" width="85%" />
  <br/>
  <em>Page 2 — Risk Analysis: Grade-Level Default Rate Distribution</em>
</div>

<br/>

<div align="center">
  <img src="docs/images/dashboard-cohort.png" alt="Cohort Analysis" width="85%" />
  <br/>
  <em>Page 3 — Vintage Cohort Analysis: Default Curves by Origination Quarter</em>
</div>

<br/>

<div align="center">
  <img src="docs/images/dashboard-simulator.png" alt="Policy Simulator" width="85%" />
  <br/>
  <em>Page 4 — Policy Simulator: Real-Time Scenario Modeling</em>
</div>
-->

**📸 Screenshots coming soon** — Run the dashboard locally to explore all 4 pages.

---

## 💡 Key Insights

### 1. Grade F & G Loans Are an Asymmetric Risk Cliff
Default rates exceed **50%** for Grade F and G loans. These segments generate disproportionate credit losses relative to their interest income, making them net-negative for the portfolio.

### 2. Policy A Delivers $78.1M in Net Profit
By halting Grade F and G originations, the bank sacrifices only **~3% of total loan volume** but eliminates a category of guaranteed losses. The net effect is a **$78.1M increase** in portfolio profitability.

### 3. Vintage Cohort Analysis Reveals Early Warning Patterns
Loans originated in certain quarters show accelerated default curves within the first 12 months, suggesting macroeconomic sensitivity. This pattern can be used for **proactive risk monitoring**.

### 4. Geographic Concentration Risk
Certain states show default rates significantly above the national average, suggesting regional economic factors that current underwriting models don't adequately capture.

---

## 📋 Business Recommendations

| # | Recommendation | Expected Impact | Priority |
|---|---------------|----------------|----------|
| 1 | **Halt Grade F & G originations** | +$78.1M net portfolio profit | 🔴 Critical |
| 2 | **Implement vintage cohort monitoring** | Early default detection (12-month window) | 🟡 High |
| 3 | **Add geographic risk scoring** | Reduce state-level concentration risk | 🟡 High |
| 4 | **Introduce sub-grade pricing tiers** | Better risk-return alignment | 🟢 Medium |
| 5 | **Build automated monthly reporting** | Continuous executive visibility | 🟢 Medium |

---

## 📁 Project Structure

```
bank-loan-portfolio-analytics/
│
├── 📂 .devcontainer/              # Dev container configuration
├── 📂 .streamlit/                 # Streamlit theme & config
├── 📂 data/                       # Raw and processed data files
├── 📂 docs/
│   ├── executive_memo.md          # Full business strategy document
│   ├── er_diagram.png             # Entity-Relationship diagram
│   └── images/                    # Dashboard screenshots (add here)
├── 📂 notebooks/                  # Jupyter notebooks for analysis
├── 📂 sql/
│   ├── etl_load.py               # ETL script for data ingestion
│   ├── 01_portfolio_overview.sql  # Portfolio summary metrics
│   ├── 02_grade_analysis.sql      # Grade-level segmentation
│   ├── ...                        # Queries 03–10
│   └── 10_final_analysis.sql      # Comprehensive analysis
│
├── app.py                         # 4-page Streamlit executive dashboard
├── generate_simulation_notebook.py # Generates policy simulation notebook
├── generate_statistical_notebook.py # Generates statistical analysis notebook
├── run_sql_scripts.py             # Automated SQL execution
├── sql_results.md                 # SQL query results documentation
├── requirements.txt               # Python dependencies
├── runtime.txt                    # Python runtime specification
├── .env.example                   # Environment variable template
├── .gitignore                     # Git ignore rules
├── LICENSE                        # MIT License
└── README.md                      # This file
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL (or free [Neon.tech](https://neon.tech) account)
- Git

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/anant-saini2006/bank-loan-portfolio-analytics.git
cd bank-loan-portfolio-analytics

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate          # macOS/Linux
# venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure database connection
cp .env.example .env
# Edit .env and paste your Neon PostgreSQL connection string

# 5. Download dataset
# Download the Lending Club 500K dataset from Kaggle
# Place the CSV file in the project root directory

# 6. Load data into database
python3 sql/etl_load.py

# 7. Launch the Executive Dashboard
streamlit run app.py
```

The dashboard will open at `http://localhost:8501` with 4 interactive pages.

---

## 🔮 Future Improvements

- [ ] Deploy dashboard to [Streamlit Community Cloud](https://streamlit.io/cloud)
- [ ] Add ML-based default prediction model (XGBoost / LightGBM)
- [ ] Implement automated monthly data refresh pipeline
- [ ] Build A/B testing framework for policy simulation variants
- [ ] Add email alerting for cohort-level early warning triggers
- [ ] Create Power BI version for enterprise deployment

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 📬 Contact

**Anant Saini** — Data Analyst · Final-Year B.Tech IT

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://linkedin.com/in/YOUR-LINKEDIN)
[![Email](https://img.shields.io/badge/Email-EA4335?style=flat-square&logo=gmail&logoColor=white)](mailto:duanantsaini2006@gmail.com)
[![Portfolio](https://img.shields.io/badge/Portfolio-000?style=flat-square&logo=vercel&logoColor=white)](https://YOUR-PORTFOLIO-URL)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/anant-saini2006)

---

<div align="center">

⭐ If you found this project useful, please consider giving it a star!

</div>
