import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv


# Page config
st.set_page_config(page_title="Bank Loan Portfolio Analytics", page_icon="🏦", layout="wide", initial_sidebar_state="expanded")

# --- Database Connection ---
@st.cache_resource
def get_engine():
    # Streamlit Community Cloud: read from Secrets dashboard
    try:
        db_url = st.secrets["DATABASE_URL"]
    except (KeyError, FileNotFoundError):
        # Local development: read from .env file
        load_dotenv()
        db_url = os.getenv("DATABASE_URL")
    if not db_url:
        st.error("DATABASE_URL not found. Set it in Streamlit Secrets (cloud) or .env (local).")
        st.stop()
    # Neon uses postgres:// but SQLAlchemy 2.x requires postgresql://
    db_url = str(db_url).strip()
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)

    try:
        return create_engine(db_url)
    except Exception as e:
        st.error(f"Failed to create engine: {e}")
        st.stop()

engine = get_engine()

# --- Data Fetching (Cached) ---
@st.cache_data(ttl=3600)
def fetch_portfolio_overview():
    query = """
        SELECT 
            COUNT(*) as total_loans,
            SUM(funded_amount) as total_funded,
            SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / 
                NULLIF(SUM(CASE WHEN loan_status IN ('Fully Paid', 'Charged Off', 'Default') THEN 1 ELSE 0 END), 0) as default_rate,
            AVG(interest_rate) * 100.0 as avg_interest_rate
        FROM loans;
    """
    return pd.read_sql(query, engine)

@st.cache_data(ttl=3600)
def fetch_volume_over_time():
    query = """
        SELECT 
            DATE_TRUNC('quarter', issue_date) as issue_quarter,
            SUM(funded_amount) as volume,
            SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / 
                NULLIF(SUM(CASE WHEN loan_status IN ('Fully Paid', 'Charged Off', 'Default') THEN 1 ELSE 0 END), 0) as default_rate
        FROM loans
        GROUP BY 1
        ORDER BY 1;
    """
    return pd.read_sql(query, engine)

@st.cache_data(ttl=3600)
def fetch_segment_data():
    query = """
        SELECT 
            grade,
            purpose,
            borrowers.home_ownership,
            SUM(funded_amount) as total_funded,
            SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END) * 100.0 / 
                NULLIF(SUM(CASE WHEN loan_status IN ('Fully Paid', 'Charged Off', 'Default') THEN 1 ELSE 0 END), 0) as default_rate,
            COUNT(*) as loan_count
        FROM loans
        JOIN borrowers ON loans.borrower_id = borrowers.borrower_id
        GROUP BY 1, 2, 3;
    """
    return pd.read_sql(query, engine)

@st.cache_data(ttl=3600)
def fetch_vintage_data():
    query = """
        SELECT 
            DATE_TRUNC('quarter', issue_date) as cohort,
            CEIL((last_payment_date - issue_date) / 30.0) as months_on_book,
            loan_status,
            COUNT(*) as loan_count
        FROM loans
        WHERE issue_date >= '2013-01-01' -- Focus on recent years for curves
        GROUP BY 1, 2, 3
    """
    return pd.read_sql(query, engine)

@st.cache_data(ttl=3600)
def fetch_simulator_data(income_min=0):
    """Grade-level aggregation for simulator — lightweight query (7 rows max)."""
    query = f"""
        SELECT 
            grade,
            SUM(funded_amount) as total_funded,
            SUM(CASE WHEN loan_status IN ('Charged Off', 'Default') THEN funded_amount ELSE 0 END) as defaulted_principal,
            SUM(CASE WHEN loan_status NOT IN ('Charged Off', 'Default') THEN funded_amount * interest_rate ELSE 0 END) as expected_interest,
            COUNT(*) as loan_count
        FROM loans 
        JOIN borrowers ON loans.borrower_id = borrowers.borrower_id
        WHERE annual_income >= {income_min}
        GROUP BY 1
        ORDER BY 1
    """
    try:
        return pd.read_sql(query, engine)
    except Exception as e:
        engine.dispose()
        st.error(f"Query failed: {e}. Please refresh the page.")
        st.stop()

# --- Sidebar Navigation ---
st.sidebar.title("🏦 Portfolio Analytics")
page = st.sidebar.radio("Navigation", ["1. Portfolio Overview", "2. Segment Drill-Down", "3. Vintage Cohorts", "4. Policy Simulator"])

# --- Page 1: Portfolio Overview ---
if page == "1. Portfolio Overview":
    st.title("Portfolio Overview")
    st.markdown("High-level key performance indicators for the consumer lending portfolio.")
    
    with st.spinner("Loading KPIs..."):
        kpi_df = fetch_portfolio_overview()
        
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Loans", f"{kpi_df['total_loans'].iloc[0]:,.0f}")
    col2.metric("Total Funded Volume", f"${kpi_df['total_funded'].iloc[0]:,.0f}")
    col3.metric("Blended Default Rate", f"{kpi_df['default_rate'].iloc[0]:.2f}%")
    col4.metric("Average Interest Rate", f"{kpi_df['avg_interest_rate'].iloc[0]:.2f}%")
    
    st.divider()
    
    with st.spinner("Loading trend data..."):
        trend_df = fetch_volume_over_time()
        
    st.subheader("Origination Volume & Default Rate Over Time")
    
    # Dual axis chart using Plotly
    fig = go.Figure()
    fig.add_trace(go.Bar(x=trend_df['issue_quarter'], y=trend_df['volume'], name='Volume ($)', marker_color='#1f77b4', yaxis='y1'))
    fig.add_trace(go.Scatter(x=trend_df['issue_quarter'], y=trend_df['default_rate'], name='Default Rate (%)', marker_color='#ff7f0e', mode='lines+markers', yaxis='y2'))
    
    fig.update_layout(
        title="Quarterly Origination vs. Risk",
        yaxis=dict(title="Funded Volume ($)", side="left"),
        yaxis2=dict(title="Default Rate (%)", side="right", overlaying="y", showgrid=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_white"
    )
    st.plotly_chart(fig, use_container_width=True)

# --- Page 2: Segment Drill-Down ---
elif page == "2. Segment Drill-Down":
    st.title("Segment Drill-Down")
    
    with st.spinner("Loading segment data..."):
        segment_df = fetch_segment_data()
        
    st.sidebar.subheader("Filters")
    valid_grades = sorted([g for g in segment_df['grade'].unique() if g is not None])
    valid_purposes = sorted([p for p in segment_df['purpose'].unique() if p is not None])
    selected_grades = st.sidebar.multiselect("Grades", options=valid_grades, default=valid_grades)
    selected_purposes = st.sidebar.multiselect("Purposes", options=valid_purposes, default=valid_purposes[:5])
    
    # Filter data
    filtered_df = segment_df[(segment_df['grade'].isin(selected_grades)) & (segment_df['purpose'].isin(selected_purposes))]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Risk by Grade")
        grade_agg = filtered_df.groupby('grade').agg({'default_rate': 'mean', 'total_funded': 'sum'}).reset_index()
        fig_grade = px.bar(grade_agg, x='grade', y='default_rate', text='default_rate', 
                           title="Average Default Rate by Grade", color='grade', 
                           color_discrete_sequence=px.colors.sequential.Reds)
        fig_grade.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        st.plotly_chart(fig_grade, use_container_width=True)
        
    with col2:
        st.subheader("Risk by Loan Purpose")
        purpose_agg = filtered_df.groupby('purpose').agg({'default_rate': 'mean', 'total_funded': 'sum'}).reset_index().sort_values('default_rate', ascending=False)
        fig_purpose = px.bar(purpose_agg, x='default_rate', y='purpose', orientation='h', 
                             title="Default Rate by Purpose", color='default_rate',
                             color_continuous_scale="Reds")
        st.plotly_chart(fig_purpose, use_container_width=True)

# --- Page 3: Vintage Cohorts ---
elif page == "3. Vintage Cohorts":
    st.title("Vintage / Cohort Analysis")
    st.markdown("Visualizing cumulative default curves by origination quarter.")
    
    with st.spinner("Calculating vintage curves..."):
        vintage_df = fetch_vintage_data()
        
    if vintage_df.empty:
        st.warning("No vintage data available.")
    else:
        # Data prep for vintage curves
        vintage_df = vintage_df[vintage_df['months_on_book'] >= 0]
        cohorts = vintage_df.groupby('cohort')['loan_count'].sum().reset_index()
        cohorts = cohorts[cohorts['loan_count'] > 1000] # Min size
        valid_cohorts = cohorts['cohort'].tolist()
        
        vintage_df = vintage_df[vintage_df['cohort'].isin(valid_cohorts)]
        
        # Calculate defaults per month per cohort
        defaults = vintage_df[vintage_df['loan_status'].isin(['Charged Off', 'Default'])]
        defaults_grouped = defaults.groupby(['cohort', 'months_on_book'])['loan_count'].sum().reset_index()
        
        # Merge with total cohort sizes
        merged = pd.merge(defaults_grouped, cohorts, on='cohort', suffixes=('_default', '_total'))
        
        # Calculate cumulative defaults
        merged['cumulative_defaults'] = merged.groupby('cohort')['loan_count_default'].cumsum()
        merged['cumulative_default_rate'] = merged['cumulative_defaults'] / merged['loan_count_total'] * 100
        
        # Format cohort names
        merged['cohort_str'] = merged['cohort'].dt.year.astype(str) + '-Q' + merged['cohort'].dt.quarter.astype(str)
        
        fig = px.line(merged, x='months_on_book', y='cumulative_default_rate', color='cohort_str',
                      title="Cumulative Default Rate by Vintage (Months on Book)",
                      labels={'months_on_book': 'Months Since Origination', 'cumulative_default_rate': 'Cumulative Default Rate (%)'})
        st.plotly_chart(fig, use_container_width=True)

# --- Page 4: Policy Simulator ---
elif page == "4. Policy Simulator":
    st.title("Business Trade-off Policy Simulator")
    st.markdown("Adjust underwriting parameters to simulate the impact on portfolio profitability.")
    
    st.sidebar.subheader("Simulation Controls")
    reject_grades = st.sidebar.multiselect("Policy A: Reject Grades", options=['A','B','C','D','E','F','G'], default=[])
    rate_hike_grades = st.sidebar.multiselect("Policy B: Reprice Grades (+2%)", options=['A','B','C','D','E','F','G'], default=[])
    income_min = st.sidebar.slider("Policy C: Min Income Gate ($)", min_value=0, max_value=100000, value=0, step=5000)
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Assumptions**")
    recovery_rate = st.sidebar.number_input("Recovery Rate (%)", value=7.77) / 100.0
    cost_of_capital = st.sidebar.number_input("Cost of Capital (%)", value=4.0) / 100.0
    elasticity_drop = st.sidebar.number_input("Rate Hike Vol Drop (%)", value=10.0) / 100.0
    
    with st.spinner("Running simulation..."):
        # Fetch baseline (all loans, no income filter) and filtered data
        base_df = fetch_simulator_data(income_min=0)
        sim_df = fetch_simulator_data(income_min=income_min)
        
    # --- Baseline calc (always full portfolio) ---
    base_vol = base_df['total_funded'].sum()
    base_default_rate = base_df['defaulted_principal'].sum() / base_vol * 100 if base_vol > 0 else 0
    base_revenue = base_df['expected_interest'].sum() - (base_vol * cost_of_capital)
    base_losses = base_df['defaulted_principal'].sum() * (1 - recovery_rate)
    base_profit = base_revenue - base_losses
    
    # --- Simulation calc (vectorized, no iterrows) ---
    # Apply Policy A: reject grades
    if reject_grades:
        sim_df = sim_df[~sim_df['grade'].isin(reject_grades)]
    
    # Apply Policy B: reprice grades (+2% rate, with volume elasticity drop)
    sim_df = sim_df.copy()
    is_repriced = sim_df['grade'].isin(rate_hike_grades)
    sim_df.loc[is_repriced, 'total_funded'] *= (1 - elasticity_drop)
    sim_df.loc[is_repriced, 'defaulted_principal'] *= (1 - elasticity_drop)
    sim_df.loc[is_repriced, 'expected_interest'] = (
        sim_df.loc[is_repriced, 'expected_interest'] * (1 - elasticity_drop)
        + sim_df.loc[is_repriced, 'total_funded'] * 0.02
    )
    
    sim_vol = sim_df['total_funded'].sum()
    sim_defaulted = sim_df['defaulted_principal'].sum()
    sim_revenue = sim_df['expected_interest'].sum() - (sim_vol * cost_of_capital)
    sim_losses = sim_defaulted * (1 - recovery_rate)
    sim_profit = sim_revenue - sim_losses
    sim_default_rate = (sim_defaulted / sim_vol * 100) if sim_vol > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Simulated Volume", f"${sim_vol:,.0f}", f"${sim_vol - base_vol:,.0f}")
    col2.metric("Simulated Default Rate", f"{sim_default_rate:.2f}%", f"{sim_default_rate - base_default_rate:.2f}%", delta_color="inverse")
    col3.metric("Simulated Net Profit", f"${sim_profit:,.0f}", f"${sim_profit - base_profit:,.0f}")
    
    st.divider()
    
    # Comparison table
    comp_df = pd.DataFrame({
        "Metric": ["Volume ($)", "Default Rate (%)", "Net Profit ($)"],
        "Baseline": [base_vol, base_default_rate, base_profit],
        "Simulated": [sim_vol, sim_default_rate, sim_profit],
        "Delta": [sim_vol - base_vol, sim_default_rate - base_default_rate, sim_profit - base_profit]
    })
    
    st.dataframe(comp_df.style.format({"Baseline": "{:,.2f}", "Simulated": "{:,.2f}", "Delta": "{:,.2f}"}), use_container_width=True)

