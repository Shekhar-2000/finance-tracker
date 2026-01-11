"""
Transactions Management Page
"""
import streamlit as st
import pandas as pd
from datetime import datetime, date
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from frontend.api_client import APIClient

st.set_page_config(page_title="Transactions", page_icon="💳", layout="wide")

api = APIClient()

if not st.session_state.get('access_token'):
    st.warning("Please login to access transactions")
    st.stop()

try:
    st.title("💳 Transaction Management")
    
    # Tabs for different views
    tab1, tab2 = st.tabs(["Add Transaction", "View Transactions"])
    
    with tab1:
        st.subheader("➕ Add New Transaction")
        
        col1, col2 = st.columns(2)
        
        with col1:
            transaction_type = st.radio(
                "Transaction Type",
                ["income", "expense"],
                horizontal=True
            )
            amount = st.number_input("Amount ($)", min_value=0.01, step=0.01, format="%.2f")
            description = st.text_input("Description")
        
        with col2:
            trans_date = st.date_input("Date", value=date.today())
            trans_time = st.time_input("Time", value=datetime.now().time())
            
            # Get categories
            try:
                categories = api.get_categories(transaction_type=transaction_type)
                category_options = {None: "No Category"}
                category_options.update({cat['id']: cat['name'] for cat in categories})
                
                selected_category = st.selectbox(
                    "Category",
                    options=list(category_options.keys()),
                    format_func=lambda x: category_options[x]
                )
            except:
                selected_category = None
                st.info("No categories available. Categories will be created automatically.")
        
        # Auto-categorize button
        if st.button("🤖 Auto-Categorize", help="Use ML to suggest a category"):
            if description:
                try:
                    suggestion = api.auto_categorize(description, amount, transaction_type)
                    if suggestion.get('category_id'):
                        selected_category = suggestion['category_id']
                        st.success(f"Suggested: {suggestion['suggested_category']} (Confidence: {suggestion['confidence']:.0%})")
                except Exception as e:
                    st.warning(f"Could not auto-categorize: {str(e)}")
        
        if st.button("💾 Save Transaction", type="primary"):
            try:
                # Combine date and time
                datetime_obj = datetime.combine(trans_date, trans_time)
                
                transaction = api.create_transaction(
                    amount=amount,
                    description=description,
                    transaction_type=transaction_type,
                    date=datetime_obj,
                    category_id=selected_category if selected_category else None
                )
                st.success(f"✅ Transaction added successfully! ID: {transaction['id']}")
                st.rerun()
            except Exception as e:
                st.error(f"Error creating transaction: {str(e)}")
    
    with tab2:
        st.subheader("📋 All Transactions")
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            filter_type = st.selectbox("Filter by Type", ["All", "income", "expense"])
        with col2:
            start_date_filter = st.date_input("Start Date", value=None)
        with col3:
            end_date_filter = st.date_input("End Date", value=None)
        
        # Get transactions
        try:
            transactions = api.get_transactions(
                transaction_type=filter_type if filter_type != "All" else None,
                start_date=datetime.combine(start_date_filter, datetime.min.time()) if start_date_filter else None,
                end_date=datetime.combine(end_date_filter, datetime.max.time()) if end_date_filter else None
            )
            
            if transactions:
                # Convert to DataFrame
                df = pd.DataFrame(transactions)
                df['date'] = pd.to_datetime(df['date'])
                df = df.sort_values('date', ascending=False)
                
                # Format for display
                df_display = df.copy()
                df_display['amount'] = df_display['amount'].apply(lambda x: f"${x:,.2f}")
                df_display['date'] = df_display['date'].dt.strftime('%Y-%m-%d %H:%M')
                df_display['transaction_type'] = df_display['transaction_type'].str.title()
                
                # Display table
                st.dataframe(
                    df_display[['id', 'date', 'transaction_type', 'amount', 'description']],
                    use_container_width=True,
                    hide_index=True
                )
                
                # Summary stats
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Transactions", len(df))
                with col2:
                    total_income = df[df['transaction_type'] == 'income']['amount'].sum()
                    st.metric("Total Income", f"${total_income:,.2f}")
                with col3:
                    total_expenses = df[df['transaction_type'] == 'expense']['amount'].sum()
                    st.metric("Total Expenses", f"${total_expenses:,.2f}")
                
                # Delete transaction
                st.subheader("🗑️ Delete Transaction")
                delete_id = st.number_input("Enter Transaction ID to delete", min_value=1, step=1)
                if st.button("Delete", type="primary"):
                    try:
                        if api.delete_transaction(int(delete_id)):
                            st.success(f"✅ Transaction {delete_id} deleted successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to delete transaction")
                    except Exception as e:
                        st.error(f"Error deleting transaction: {str(e)}")
            else:
                st.info("No transactions found. Add your first transaction above!")
        
        except Exception as e:
            st.error(f"Error loading transactions: {str(e)}")

except Exception as e:
    st.error(f"Error: {str(e)}")
