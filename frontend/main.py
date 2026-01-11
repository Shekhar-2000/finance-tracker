"""
Finance Tracker - Streamlit Frontend
Main entry point for the application
"""
import streamlit as st
import sys
import re
from pathlib import Path
# Add parent directory to path to allow imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from frontend.api_client import APIClient
import requests

st.set_page_config(
    page_title="Finance Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #2ecc71;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

api = APIClient()

# Initialize session state
if 'access_token' not in st.session_state:
    st.session_state.access_token = None
if 'user_info' not in st.session_state:
    st.session_state.user_info = None
if 'page' not in st.session_state:
    st.session_state.page = 'login'

def check_api_connection():
    """Check if FastAPI backend is running"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def login_page():
    """Login/Register page"""
    st.markdown('<h1 class="main-header">💰 Finance Tracker</h1>', unsafe_allow_html=True)
    
    # Check API connection
    if not check_api_connection():
        st.error("⚠️ Cannot connect to API server. Please make sure the FastAPI server is running on http://localhost:8000")
        st.info("Start the server by running: `uvicorn app.main:app --reload`")
        return
    
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
    
    with tab1:
        st.subheader("Login to Your Account")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        
        if st.button("Login", type="primary", use_container_width=True):
            if username and password:
                try:
                    result = api.login(username, password)
                    st.success("✅ Login successful!")
                    st.session_state.page = 'dashboard'
                    st.rerun()
                except Exception as e:
                    st.error(f"Login failed: {str(e)}")
            else:
                st.warning("Please enter both username and password")
    
    with tab2:
        st.subheader("Create New Account")
        reg_username = st.text_input("Username", key="reg_username")
        reg_email = st.text_input("Email", key="reg_email")
        
        # Password input with validation
        password_help = "Password must be at least 8 characters with one uppercase letter and one special character"
        reg_password = st.text_input(
            "Password", 
            type="password", 
            key="reg_password", 
            help=password_help
        )
        
        # Password requirements display
        st.markdown("**Password Requirements:**")
        col1, col2 = st.columns(2)
        with col1:
            if reg_password:
                length_ok = len(reg_password) >= 8
                upper_ok = any(c.isupper() for c in reg_password)
                special_ok = bool(re.search(r'[^a-zA-Z0-9\s]', reg_password))
                
                st.markdown(f"{'✅' if length_ok else '❌'} At least 8 characters")
                st.markdown(f"{'✅' if upper_ok else '❌'} One uppercase letter")
                st.markdown(f"{'✅' if special_ok else '❌'} One special character")
                
                password_valid = length_ok and upper_ok and special_ok
            else:
                st.markdown("❌ At least 8 characters")
                st.markdown("❌ One uppercase letter")
                st.markdown("❌ One special character")
                password_valid = False
        
        reg_full_name = st.text_input("Full Name (Optional)", key="reg_full_name")
        reg_role = st.radio(
            "User Role",
            ["salaried", "businessman"],
            horizontal=True,
            key="reg_role"
        )
        
        # Password validation warning
        if reg_password:
            password_bytes = len(reg_password.encode('utf-8'))
            if password_bytes > 72:
                st.warning("⚠️ Password is too long (max 72 bytes). It will be truncated.")
        
        if st.button("Register", type="primary", use_container_width=True):
            if reg_username and reg_email and reg_password:
                # Client-side validation
                if not password_valid:
                    st.error("❌ Password does not meet requirements. Please check the requirements above.")
                else:
                    try:
                        result = api.register(
                            username=reg_username,
                            email=reg_email,
                            password=reg_password,
                            role=reg_role,
                            full_name=reg_full_name if reg_full_name else None
                        )
                        st.success("✅ Registration successful! Please login.")
                        # Clear form
                        st.session_state.reg_username = ""
                        st.session_state.reg_email = ""
                        st.session_state.reg_password = ""
                        st.session_state.reg_full_name = ""
                        st.rerun()
                    except Exception as e:
                        error_msg = str(e)
                        # Clean up error message if it's nested
                        if "Registration failed: " in error_msg:
                            error_msg = error_msg.replace("Registration failed: ", "")
                        st.error(f"Registration failed: {error_msg}")
            else:
                st.warning("Please fill in all required fields")

# Main app logic
if not st.session_state.get('access_token'):
    login_page()
else:
    # Sidebar for logged-in users
    with st.sidebar:
        st.title("💰 Finance Tracker")
        
        user_info = st.session_state.get('user_info')
        if user_info:
            st.write(f"**Welcome, {user_info.get('username', 'User')}!**")
            st.write(f"Role: {user_info.get('role', 'N/A').title()}")
        
        st.divider()
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.access_token = None
            st.session_state.user_info = None
            st.rerun()
    
    # Welcome page when logged in
    st.markdown('<h1 class="main-header">💰 Finance Tracker</h1>', unsafe_allow_html=True)
    st.success("✅ You're logged in! Use the sidebar to navigate to different pages.")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("### 📊 Dashboard")
        st.markdown("View your financial overview, trends, and insights")
    
    with col2:
        st.markdown("### 💳 Transactions")
        st.markdown("Add, view, and manage your income and expenses")
    
    with col3:
        st.markdown("### 🎯 Budgets")
        st.markdown("Create and track your budgets")
    
    with col4:
        st.markdown("### 🤖 ML Insights")
        st.markdown("Get AI-powered predictions and analysis")
