"""
Main Dashboard Page - Role-based financial overview
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from frontend.api_client import APIClient

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

api = APIClient()

if not st.session_state.get('access_token'):
    st.warning("Please login to access the dashboard")
    st.stop()

try:
    user_info = st.session_state.get('user_info') or api.get_current_user()
    user_role = user_info.get('role', 'salaried')
    
    st.title(f"📊 {user_role.title()} Dashboard")
    
    # Period selector
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        period = st.selectbox("Select Period", ["week", "month", "year"], index=1)
    
    # Get financial summary
    summary = api.get_financial_summary(period=period)
    
    # Key Metrics
    st.subheader("💰 Financial Overview")
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    
    with metric_col1:
        st.metric("Total Income", f"${summary['total_income']:,.2f}", delta=None)
    
    with metric_col2:
        st.metric("Total Expenses", f"${summary['total_expenses']:,.2f}", 
                 delta=f"-${summary['total_expenses']:,.2f}")
    
    with metric_col3:
        savings = summary['net_savings']
        savings_color = "normal" if savings >= 0 else "inverse"
        st.metric("Net Savings", f"${savings:,.2f}", 
                 delta=f"${savings:,.2f}", delta_color=savings_color)
    
    with metric_col4:
        if summary['total_income'] > 0:
            savings_rate = (savings / summary['total_income']) * 100
            st.metric("Savings Rate", f"{savings_rate:.1f}%")
        else:
            st.metric("Savings Rate", "0%")
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Income vs Expenses")
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name='Income',
            x=['Income', 'Expenses'],
            y=[summary['total_income'], summary['total_expenses']],
            marker_color=['#2ecc71', '#e74c3c']
        ))
        fig.update_layout(
            height=300,
            showlegend=False,
            margin=dict(l=0, r=0, t=0, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Spending by Category")
        try:
            spending_data = api.get_spending_by_category()
            if spending_data:
                df_spending = pd.DataFrame(spending_data)
                fig = px.pie(
                    df_spending, 
                    values='total_amount', 
                    names='category_name',
                    hole=0.4
                )
                fig.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No spending data available for this period")
        except Exception as e:
            st.info("No spending data available")
    
    # Trends Chart
    st.subheader("📈 Financial Trends (Last 6 Months)")
    try:
        trends_data = api.get_trends(period="month")
        if trends_data and 'trends' in trends_data:
            df_trends = pd.DataFrame(trends_data['trends'])
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_trends['period'],
                y=df_trends['income'],
                name='Income',
                line=dict(color='#2ecc71', width=3)
            ))
            fig.add_trace(go.Scatter(
                x=df_trends['period'],
                y=df_trends['expenses'],
                name='Expenses',
                line=dict(color='#e74c3c', width=3)
            ))
            fig.add_trace(go.Scatter(
                x=df_trends['period'],
                y=df_trends['savings'],
                name='Savings',
                line=dict(color='#3498db', width=3)
            ))
            fig.update_layout(
                height=400,
                xaxis_title="Period",
                yaxis_title="Amount ($)",
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No trend data available yet. Add transactions to see trends.")
    except Exception as e:
        st.info("No trend data available yet")
    
    # Role-specific insights
    if user_role == "businessman":
        st.subheader("💼 Business Insights")
        st.info("""
        **Business Profile Features:**
        - Track business revenue and expenses separately
        - Monitor profit margins
        - Analyze business spending patterns
        """)
    else:
        st.subheader("💼 Personal Finance Insights")
        st.info("""
        **Salaried Profile Features:**
        - Track salary and personal expenses
        - Monitor savings goals
        - Analyze spending habits
        """)

except Exception as e:
    st.error(f"Error loading dashboard: {str(e)}")
