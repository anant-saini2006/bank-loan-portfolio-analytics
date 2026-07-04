# Bank Loan Portfolio Risk & Analytics System

An end-to-end data analytics and risk modeling project analyzing 500,000 retail bank loans to optimize underwriting policies. The system uses a modern data stack to process Kaggle data into a cloud data warehouse, analyzes it with statistical rigor, and presents interactive policy simulations to executives.

## 🚀 Key Business Impact
Through statistical analysis and cohort tracking, we identified that **Grade F and G loans represent an asymmetric risk cliff**, defaulting at >50% rates.
We designed and simulated **Policy A (Halting F & G originations)**, which sacrifices just ~3% of volume but increases net portfolio profit by **$78.1 Million** by eliminating guaranteed credit losses.

*For the full strategic write-up, read the [Executive Memo](docs/executive_memo.md).*

## 🏗️ Architecture

```mermaid
graph LR
    A[Raw Kaggle CSV] -->|etl_load.py| B[(Neon PostgreSQL)]
    B -->|01-10 SQL Queries| C(SQL Analytics)
    B -->|Pandas/SciPy| D(Statistical Analysis)
    B -->|Streamlit + Plotly| E[Executive Dashboard]
    D -->|Simulations| E
```

## 📂 Project Structure

*   `/sql/`: Contains the `etl_load.py` script and all `01-10` SQL query scripts for database definition and portfolio analysis.
*   `/docs/`: Contains the Entity-Relationship Diagram and the final Executive Memo.
*   `app.py`: The interactive 4-page Streamlit dashboard for executives to drill down into segments and run real-time policy simulations.
*   `generate_statistical_notebook.py`: Generates the Jupyter notebook containing Chi-Square, ANOVA, and Vintage Cohort statistical models.

## ⚙️ How to Run Locally

### 1. Database Setup
1. Create a free account at [Neon.tech](https://neon.tech/) and grab your PostgreSQL connection string.
2. Clone this repo and create a `.env` file from the example:
   ```bash
   cp .env.example .env
   ```
3. Paste your Neon connection string into `.env`.

### 2. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Load the Data
Download the Lending Club 500k dataset from Kaggle, place it in the root directory, and run the ETL script (this will chunk the CSV and insert it into Neon):
```bash
python3 sql/etl_load.py
```

### 4. Launch the Executive Dashboard
Run the Streamlit application to interact with the data and Policy Simulator:
```bash
streamlit run app.py
```
