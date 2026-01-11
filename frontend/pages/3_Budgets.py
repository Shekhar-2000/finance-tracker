"""
Budget Management Page
"""
import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from frontend.api_client import APIClient

st.set_page_config(page_title="Budgets", page_icon="🎯", layout="wide")

api = APIClient()

if not st.session_state.get('access_token'):
    st.warning("Please login to access budgets")
    st.stop()

try:
    st.title("🎯 Budget Management")
    
    tab1, tab2 = st.tabs(["Create Budget", "View Budgets"])
    
    with tab1:
        st.subheader("➕ Create New Budget")
        
        col1, col2 = st.columns(2)
        
        with col1:
            budget_amount = st.number_input("Budget Amount ($)", min_value=0.01, step=0.01, format="%.2f")
            period = st.selectbox("Period", ["monthly", "weekly", "yearly"])
            
            # Get expense categories for budget
            try:
                categories = api.get_categories(transaction_type="expense")
                category_options = {None: "All Categories"}
                category_options.update({cat['id']: cat['name'] for cat in categories})
                
                selected_category = st.selectbox(
                    "Category (Optional)",
                    options=list(category_options.keys()),
                    format_func=lambda x: category_options[x]
                )
            except:
                selected_category = None
        
        with col2:
            start_date = st.date_input("Start Date", value=date.today().replace(day=1))
            
            # Calculate end date based on period
            if period == "monthly":
                if start_date.month == 12:
                    end_date = start_date.replace(year=start_date.year + 1, month=1)
                else:
                    end_date = start_date.replace(month=start_date.month + 1)
                end_date = end_date - timedelta(days=1)
            elif period == "weekly":
                end_date = start_date + timedelta(days=6)
            else:  # yearly
                end_date = start_date.replace(year=start_date.year + 1) - timedelta(days=1)
            
            st.date_input("End Date", value=end_date, disabled=True)
        
        if st.button("💾 Create Budget", type="primary"):
            try:
                budget = api.create_budget(
                    amount=budget_amount,
                    period=period,
                    start_date=datetime.combine(start_date, datetime.min.time()),
                    end_date=datetime.combine(end_date, datetime.max.time()),
                    category_id=selected_category if selected_category else None
                )
                st.success(f"✅ Budget created successfully! ID: {budget['id']}")
                st.rerun()
            except Exception as e:
                st.error(f"Error creating budget: {str(e)}")
    
    with tab2:
        st.subheader("📊 Your Budgets")
        
        try:
            budgets = api.get_budgets()
            
            if budgets:
                df = pd.DataFrame(budgets)
                df['start_date'] = pd.to_datetime(df['start_date'])
                df['end_date'] = pd.to_datetime(df['end_date'])
                df['amount'] = df['amount'].apply(lambda x: f"${x:,.2f}")
                df['start_date'] = df['start_date'].dt.strftime('%Y-%m-%d')
                df['end_date'] = df['end_date'].dt.strftime('%Y-%m-%d')
                
                st.dataframe(
                    df[['id', 'period', 'amount', 'start_date', 'end_date']],
                    use_container_width=True,
                    hide_index=True
                )
                
                # Budget progress visualization
                st.subheader("📈 Budget Progress")
                
                # Get current spending
                summary = api.get_financial_summary(period="month")
                
                # Simple progress bars
                for budget in budgets:
                    budget_amount = float(budget['amount'])
                    current_spending = summary['total_expenses']
                    progress = min(current_spending / budget_amount, 1.0) if budget_amount > 0 else 0
                    
                    st.write(f"**Budget: ${budget_amount:,.2f} ({budget['period']})**")
                    st.progress(progress)
                    st.write(f"Spent: ${current_spending:,.2f} / ${budget_amount:,.2f} ({progress*100:.1f}%)")
                    
                    if current_spending > budget_amount:
                        st.warning("⚠️ Budget exceeded!")
                    elif progress > 0.8:
                        st.warning("⚠️ Approaching budget limit")
                    else:
                        st.success("✅ Within budget")
                    
                    st.divider()
            else:
                st.info("No budgets created yet. Create your first budget above!")
        
        except Exception as e:
            st.error(f"Error loading budgets: {str(e)}")

except Exception as e:
    st.error(f"Error: {str(e)}")
