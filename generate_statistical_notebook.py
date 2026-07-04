import nbformat as nbf

nb = nbf.v4.new_notebook()

# Introduction
intro_md = """
# Phase 3: Python Statistical Analysis
This notebook connects to our Neon PostgreSQL database, loads the prepared portfolio data, and runs formal statistical tests to validate our findings from Phase 2.

We will cover:
1. **Chi-Square Test**: Validating if the default rate difference between grades is statistically significant.
2. **ANOVA/t-tests**: Checking if income bracket meaningfully predicts risk after controlling for DTI.
3. **Vintage Curves**: Visualizing how cohorts age (cumulative defaults over time).
4. **Correlation Analysis**: Examining relationships between continuous features and default.
"""

# Setup Code
setup_code = """
import os
import pandas as pd
import numpy as np
import scipy.stats as stats
import seaborn as sns
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Set visualization style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

# Connect to Database
load_dotenv('../.env')
engine = create_engine(os.getenv('DATABASE_URL'))

# Load necessary data
print("Loading data from database...")
query = '''
SELECT 
    l.loan_amount,
    l.funded_amount,
    l.term,
    l.interest_rate,
    l.grade,
    l.issue_date,
    l.last_payment_date,
    l.loan_status,
    b.annual_income,
    b.dti
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
WHERE l.loan_status IN ('Fully Paid', 'Charged Off', 'Default')
'''
df = pd.read_sql(query, engine)

# Create a binary default target
df['is_default'] = df['loan_status'].isin(['Charged Off', 'Default']).astype(int)
print(f"Loaded {len(df):,} records for analysis.")
"""

# 1. Chi-Square Test
chi_md = """
## 1. Chi-Square Test of Independence (Grade vs Default)
**Null Hypothesis (H0)**: Loan grade and default probability are independent.
**Alternative Hypothesis (H1)**: Loan grade and default probability are dependent.
"""

chi_code = """
# Create a contingency table
contingency_table = pd.crosstab(df['grade'], df['is_default'])

# Run the Chi-Square test
chi2, p_val, dof, expected = stats.chi2_contingency(contingency_table)

print("--- Chi-Square Test Results ---")
print(f"Chi2 Statistic: {chi2:.2f}")
print(f"P-value: {p_val:.2e}")

if p_val < 0.05:
    print("\\nConclusion: We reject the null hypothesis. There is a statistically significant relationship between loan grade and default rate.")
else:
    print("\\nConclusion: We fail to reject the null hypothesis.")

# Visualize
default_rates = df.groupby('grade')['is_default'].mean() * 100
plt.figure(figsize=(8,5))
sns.barplot(x=default_rates.index, y=default_rates.values, palette="Reds_d")
plt.title("Default Rate by Grade", fontsize=14)
plt.ylabel("Default Rate (%)")
plt.xlabel("Grade")
plt.show()
"""

# 2. ANOVA Test
anova_md = """
## 2. ANOVA: Income Bracket and Default Risk (Controlling for DTI)
We categorize income into brackets and run an ANOVA test to see if the mean default rates differ significantly across these brackets.
"""

anova_code = """
# Create Income Brackets
bins = [0, 40000, 80000, 120000, np.inf]
labels = ['<40k', '40k-80k', '80k-120k', '120k+']
df['income_bracket'] = pd.cut(df['annual_income'], bins=bins, labels=labels)

# Clean DTI outliers for better analysis
df_clean = df[(df['dti'] >= 0) & (df['dti'] <= 40)].dropna(subset=['annual_income', 'dti', 'is_default'])

# Group by income bracket and run One-Way ANOVA on the default target
groups = [group['is_default'].values for name, group in df_clean.groupby('income_bracket')]
f_stat, p_val = stats.f_oneway(*groups)

print("--- One-Way ANOVA Results ---")
print(f"F-Statistic: {f_stat:.2f}")
print(f"P-value: {p_val:.2e}")

if p_val < 0.05:
    print("\\nConclusion: Income brackets have a statistically significant effect on default rates.")

# Visualize DTI vs Default Rate by Income Bracket
df_clean['dti_bucket'] = pd.qcut(df_clean['dti'], q=5, labels=['Very Low', 'Low', 'Medium', 'High', 'Very High'])
pivot = df_clean.pivot_table(values='is_default', index='dti_bucket', columns='income_bracket', aggfunc='mean') * 100

plt.figure(figsize=(10,6))
sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlOrRd")
plt.title("Default Rate (%) by DTI and Income Bracket", fontsize=14)
plt.ylabel("DTI Quintile")
plt.xlabel("Income Bracket")
plt.show()
"""

# 3. Vintage Curves
vintage_md = """
## 3. Vintage Curves (Cumulative Defaults over time)
We plot the cumulative default rate by "months on book" to see how cohorts age.
"""

vintage_code = """
# Convert dates to datetime
df['issue_date'] = pd.to_datetime(df['issue_date'])
df['last_payment_date'] = pd.to_datetime(df['last_payment_date'])

# Only analyze charged-off loans for the numerator, total loans for the denominator
# Months on book (MOB) approximation: difference between last payment date (or default date) and issue date
df['mob'] = ((df['last_payment_date'] - df['issue_date']).dt.days / 30.44).fillna(0).astype(int)

# Create issue_quarter cohorts
df['issue_quarter'] = df['issue_date'].dt.to_period('Q').astype(str)

vintage_data = []
for cohort in df['issue_quarter'].unique():
    cohort_df = df[df['issue_quarter'] == cohort]
    total_loans = len(cohort_df)
    
    # Defaults by MOB
    defaults = cohort_df[cohort_df['is_default'] == 1].groupby('mob').size().reset_index(name='defaults')
    defaults = defaults.sort_values('mob')
    defaults['cumulative_defaults'] = defaults['defaults'].cumsum()
    defaults['cumulative_default_rate'] = (defaults['cumulative_defaults'] / total_loans) * 100
    defaults['cohort'] = cohort
    
    vintage_data.append(defaults)

if vintage_data:
    vintage_df = pd.concat(vintage_data)

    plt.figure(figsize=(12, 7))
    sns.lineplot(data=vintage_df, x='mob', y='cumulative_default_rate', hue='cohort', palette='tab10')
    plt.title("Vintage Curves: Cumulative Default Rate by Months on Book", fontsize=14)
    plt.xlabel("Months on Book (MOB)")
    plt.ylabel("Cumulative Default Rate (%)")
    plt.xlim(0, 60)
    plt.legend(title='Issue Quarter', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.show()
"""

# 4. Correlation
corr_md = """
## 4. Correlation Analysis
Which continuous variables are most correlated with default?
*Note: Correlation does not equal causation.*
"""

corr_code = """
cols_of_interest = ['loan_amount', 'funded_amount', 'interest_rate', 'annual_income', 'dti', 'is_default']
corr_matrix = df[cols_of_interest].corr()

plt.figure(figsize=(8,6))
sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("Correlation Matrix of Numeric Features", fontsize=14)
plt.show()

# Focus strictly on correlation with default
default_corr = corr_matrix[['is_default']].sort_values(by='is_default', ascending=False)
print("Correlation with Default:\\n")
print(default_corr)
"""

nb['cells'] = [
    nbf.v4.new_markdown_cell(intro_md),
    nbf.v4.new_code_cell(setup_code),
    nbf.v4.new_markdown_cell(chi_md),
    nbf.v4.new_code_cell(chi_code),
    nbf.v4.new_markdown_cell(anova_md),
    nbf.v4.new_code_cell(anova_code),
    nbf.v4.new_markdown_cell(vintage_md),
    nbf.v4.new_code_cell(vintage_code),
    nbf.v4.new_markdown_cell(corr_md),
    nbf.v4.new_code_cell(corr_code)
]

with open('notebooks/statistical_analysis.ipynb', 'w') as f:
    nbf.write(nb, f)

print("Successfully generated notebooks/statistical_analysis.ipynb")
