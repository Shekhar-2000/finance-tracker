"""
Machine Learning Insights Page
"""
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from frontend.api_client import APIClient

st.set_page_config(page_title="ML Insights", page_icon="🤖", layout="wide")

api = APIClient()

if not st.session_state.get('access_token'):
    st.warning("Please login to access ML insights")
    st.stop()

try:
    st.title("🤖 Machine Learning Insights")
    
    st.markdown("""
    ### AI-Powered Financial Analysis
    Get intelligent insights about your spending patterns, predictions, and anomalies.
    """)
    
    tab1, tab2, tab3 = st.tabs(["Spending Predictions", "Anomaly Detection", "Auto-Categorization"])
    
    with tab1:
        st.subheader("🔮 Future Spending Predictions")
        st.markdown("Predict your future spending based on historical patterns using ML.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Get categories
            try:
                categories = api.get_categories(transaction_type="expense")
                category_names = [cat['name'] for cat in categories]
                
                selected_category = st.selectbox("Select Category", category_names)
            except:
                st.info("No expense categories available")
                selected_category = None
        
        with col2:
            prediction_period = st.selectbox("Prediction Period", ["week", "month", "year"], index=1)
        
        if st.button("🔮 Predict Spending", type="primary") and selected_category:
            try:
                with st.spinner("Analyzing patterns and making predictions..."):
                    prediction = api.predict_spending(selected_category, prediction_period)
                
                st.success("✅ Prediction generated!")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(
                        "Predicted Amount",
                        f"${prediction['predicted_amount']:,.2f}",
                        help="ML-predicted spending for the selected period"
                    )
                with col2:
                    confidence_pct = prediction['confidence'] * 100
                    st.metric(
                        "Confidence",
                        f"{confidence_pct:.1f}%",
                        help="Model confidence in the prediction"
                    )
                with col3:
                    st.metric(
                        "Period",
                        prediction['next_period'].title(),
                        help="Time period for prediction"
                    )
                
                # Visualization
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=[selected_category],
                    y=[prediction['predicted_amount']],
                    marker_color='#3498db',
                    text=[f"${prediction['predicted_amount']:,.2f}"],
                    textposition='auto'
                ))
                fig.update_layout(
                    title=f"Predicted Spending for {selected_category}",
                    yaxis_title="Amount ($)",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error generating prediction: {str(e)}")
                st.info("Make sure you have historical transactions in this category")
    
    with tab2:
        st.subheader("🔍 Anomaly Detection")
        st.markdown("Detect unusual transactions using Isolation Forest algorithm.")
        
        # Get transactions
        try:
            transactions = api.get_transactions()
            
            if transactions:
                transaction_options = {
                    f"{t['id']} - {t['description']} (${t['amount']:.2f})": t['id']
                    for t in transactions
                }
                
                selected_transaction = st.selectbox(
                    "Select Transaction to Analyze",
                    options=list(transaction_options.keys())
                )
                
                if st.button("🔍 Detect Anomaly", type="primary"):
                    transaction_id = transaction_options[selected_transaction]
                    
                    try:
                        with st.spinner("Analyzing transaction..."):
                            # Note: This endpoint needs transaction_id, but we need to implement it
                            # For now, show a placeholder
                            st.info("Anomaly detection requires backend implementation. This feature analyzes transaction patterns to identify unusual spending.")
                            
                            # Simulated result (replace with actual API call when implemented)
                            st.warning("⚠️ This feature requires the detect-anomalies endpoint to be fully implemented")
                    
                    except Exception as e:
                        st.error(f"Error detecting anomaly: {str(e)}")
            else:
                st.info("No transactions available for anomaly detection")
        
        except Exception as e:
            st.error(f"Error loading transactions: {str(e)}")
    
    with tab3:
        st.subheader("🏷️ Auto-Categorization")
        st.markdown("Use ML to automatically categorize your transactions based on description and amount.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            description = st.text_input("Transaction Description", placeholder="e.g., Starbucks Coffee")
            amount = st.number_input("Amount ($)", min_value=0.01, step=0.01, format="%.2f")
        
        with col2:
            transaction_type = st.radio(
                "Transaction Type",
                ["income", "expense"],
                horizontal=True
            )
        
        if st.button("🤖 Auto-Categorize", type="primary") and description:
            try:
                with st.spinner("Analyzing transaction..."):
                    suggestion = api.auto_categorize(description, amount, transaction_type)
                
                st.success("✅ Category suggestion generated!")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric(
                        "Suggested Category",
                        suggestion.get('suggested_category', 'Uncategorized')
                    )
                with col2:
                    confidence_pct = suggestion.get('confidence', 0) * 100
                    st.metric(
                        "Confidence",
                        f"{confidence_pct:.1f}%"
                    )
                
                if suggestion.get('category_id'):
                    st.info(f"✅ Category ID: {suggestion['category_id']} - You can use this when creating the transaction")
                else:
                    st.warning("⚠️ No matching category found. You may need to create a new category.")
            
            except Exception as e:
                st.error(f"Error auto-categorizing: {str(e)}")
        
        st.markdown("---")
        st.markdown("""
        ### How Auto-Categorization Works
        
        1. **Keyword Matching**: Analyzes transaction description for keywords
        2. **Pattern Recognition**: Learns from your historical transactions
        3. **Confidence Scoring**: Provides confidence level for each suggestion
        
        The more transactions you add, the smarter the categorization becomes!
        """)

except Exception as e:
    st.error(f"Error: {str(e)}")
