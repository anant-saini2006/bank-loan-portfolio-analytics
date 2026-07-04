import nbformat as nbf

nb = nbf.v4.new_notebook()

# 1. Introduction
intro_md = """
# Phase 4: Business Trade-off Simulation
This notebook translates our risk analysis into dollar-denominated business decisions. 

We will calculate the Expected Loss and Expected Revenue for every loan in the portfolio, establishing a baseline net profit. Then, we will simulate 3 distinct underwriting policy changes to see how they impact overall volume, default rates, and the bottom line.

**Assumptions**:
- **Recovery Rate**: 7.77% (Derived from the historical average of total recoveries vs funded amount on defaulted loans in the raw Lending Club dataset).
- **Cost of Capital**: 4.0% (The bank's cost to fund the loans).
- **Price Elasticity (Policy B)**: 10% volume drop (This is purely an **illustrative modeled assumption**, as we do not have application rejection data to calculate true price elasticity for rate hikes).
- **Duration**: For simplicity in this simulation, we treat `interest_rate` as the total yield over the loan's life, minus the cost of capital.
"""

# 2. Setup and Data Loading
setup_code = """
import os
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
from dotenv import load_dotenv

sns.set_theme(style="whitegrid")

# Connect to Database
load_dotenv('../.env')
engine = create_engine(os.getenv('DATABASE_URL'))

print("Loading data...")
query = '''
SELECT 
    l.loan_amount,
    l.funded_amount,
    l.term,
    l.interest_rate,
    l.grade,
    l.loan_status,
    b.annual_income,
    b.dti
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
WHERE l.loan_status IN ('Fully Paid', 'Charged Off', 'Default')
'''
df = pd.read_sql(query, engine)
df['is_default'] = df['loan_status'].isin(['Charged Off', 'Default']).astype(int)
print(f"Loaded {len(df):,} records for simulation.")
"""

# 3. Financial Modeling (Baseline)
financials_md = """
## Baseline Financial Model
We calculate the profit for each loan using:
- **Revenue**: `Funded Amount * (Interest Rate - Cost of Capital)` for loans that do not default.
- **Loss**: `Funded Amount * (1 - Recovery Rate)` for loans that default.
"""

financials_code = """
RECOVERY_RATE = 0.0777
COST_OF_CAPITAL = 0.04

# Calculate loan-level profit
def calculate_profit(row):
    if row['is_default'] == 1:
        # Loss scenario (we lose principal, offset by recovery rate)
        return -(row['funded_amount'] * (1 - RECOVERY_RATE))
    else:
        # Success scenario (we earn interest spread)
        return row['funded_amount'] * (row['interest_rate'] - COST_OF_CAPITAL)

df['net_profit'] = df.apply(calculate_profit, axis=1)

baseline_volume = df['funded_amount'].sum()
baseline_defaults = df['is_default'].mean()
baseline_profit = df['net_profit'].sum()

print("--- Baseline Portfolio Metrics ---")
print(f"Total Volume Funded: ${baseline_volume:,.0f}")
print(f"Blended Default Rate: {baseline_defaults*100:.2f}%")
print(f"Total Net Profit: ${baseline_profit:,.0f}")
"""

# 4. Scenarios
scenarios_md = """
## Simulating Policy Changes

We will simulate three alternative underwriting policies:

1. **Policy A: Tighten the Floor**
   - *Action*: Reject all Grade F and G loans.
   - *Hypothesis*: Reduces defaults significantly but costs us high-yield volume.
   
2. **Policy B: Rate Repricing (Risk-Based Pricing)**
   - Increase interest rates on D, E, F, G grades by 2.0% (200 bps).
   - *Assumption*: This leads to a 10% drop in originated volume in those tiers due to price elasticity (Note: This 10% elasticity is purely an **illustrative modeled assumption**, not calculated from historical data, to simulate real-world applicant drop-off).
   
3. **Policy C: Income Gate**
   - *Action*: Reject any loan over $20,000 if the borrower's annual income is less than $50,000.
"""

scenarios_code = """
results = []

# Baseline
results.append({
    'Policy': 'Baseline',
    'Volume ($)': baseline_volume,
    'Default Rate (%)': baseline_defaults * 100,
    'Net Profit ($)': baseline_profit
})

# Policy A: Tighten the Floor (Reject F & G)
df_A = df[~df['grade'].isin(['F', 'G'])].copy()
results.append({
    'Policy': 'A: Reject F & G',
    'Volume ($)': df_A['funded_amount'].sum(),
    'Default Rate (%)': df_A['is_default'].mean() * 100,
    'Net Profit ($)': df_A['net_profit'].sum()
})

# Policy B: Rate Repricing (+200 bps on D-G, 10% volume drop)
df_B = df.copy()
# Identify target grades
target_mask = df_B['grade'].isin(['D', 'E', 'F', 'G'])

# Simulate 10% volume drop by randomly dropping 10% of these rows
drop_indices = df_B[target_mask].sample(frac=0.10, random_state=42).index
df_B = df_B.drop(drop_indices)

# Re-calculate target mask after drops
target_mask = df_B['grade'].isin(['D', 'E', 'F', 'G'])

# Apply +2% rate
df_B.loc[target_mask, 'interest_rate'] += 0.02
# Recalculate profit
df_B['net_profit'] = df_B.apply(calculate_profit, axis=1)

results.append({
    'Policy': 'B: Reprice D-G (+2%)',
    'Volume ($)': df_B['funded_amount'].sum(),
    'Default Rate (%)': df_B['is_default'].mean() * 100,
    'Net Profit ($)': df_B['net_profit'].sum()
})

# Policy C: Income Gate (Reject >$20k if Income < $50k)
reject_mask = (df['loan_amount'] > 20000) & (df['annual_income'] < 50000)
df_C = df[~reject_mask].copy()

results.append({
    'Policy': 'C: Income Gate',
    'Volume ($)': df_C['funded_amount'].sum(),
    'Default Rate (%)': df_C['is_default'].mean() * 100,
    'Net Profit ($)': df_C['net_profit'].sum()
})

# Combine results
results_df = pd.DataFrame(results)

# Calculate Deltas from Baseline
baseline_row = results_df.iloc[0]
results_df['Profit Delta ($)'] = results_df['Net Profit ($)'] - baseline_row['Net Profit ($)']

# Formatting for display
format_dict = {
    'Volume ($)': '${:,.0f}',
    'Default Rate (%)': '{:.2f}%',
    'Net Profit ($)': '${:,.0f}',
    'Profit Delta ($)': '${:,.0f}'
}
display_df = results_df.style.format(format_dict).hide(axis='index')

print(results_df.to_markdown(index=False))
"""

# 5. Visualization
viz_md = """
## Visualizing the Trade-offs
"""

viz_code = """
# Plot Profit Deltas
plt.figure(figsize=(10, 6))
colors = ['gray' if p == 'Baseline' else 'green' if d > 0 else 'red' for p, d in zip(results_df['Policy'], results_df['Profit Delta ($)'])]
sns.barplot(data=results_df, x='Policy', y='Net Profit ($)', palette=colors)
plt.title("Net Profit by Policy Scenario", fontsize=16)
plt.ylabel("Net Profit ($)")
plt.xlabel("Policy Scenario")

# Add text labels on top of bars
for index, row in results_df.iterrows():
    val = row['Net Profit ($)']
    plt.text(index, val, f"${val:,.0f}", color='black', ha="center", va="bottom", fontsize=11)

plt.tight_layout()
plt.show()
"""


nb['cells'] = [
    nbf.v4.new_markdown_cell(intro_md),
    nbf.v4.new_code_cell(setup_code),
    nbf.v4.new_markdown_cell(financials_md),
    nbf.v4.new_code_cell(financials_code),
    nbf.v4.new_markdown_cell(scenarios_md),
    nbf.v4.new_code_cell(scenarios_code),
    nbf.v4.new_markdown_cell(viz_md),
    nbf.v4.new_code_cell(viz_code)
]

with open('notebooks/trade_off_simulation.ipynb', 'w') as f:
    nbf.write(nb, f)

print("Successfully generated notebooks/trade_off_simulation.ipynb")
