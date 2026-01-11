"""
API Client for connecting Streamlit frontend to FastAPI backend
"""
import requests
from typing import Optional, Dict, List
from datetime import datetime
import streamlit as st

API_BASE_URL = "http://localhost:8000/api"


class APIClient:
    def __init__(self):
        self.base_url = API_BASE_URL
        if 'access_token' not in st.session_state:
            st.session_state.access_token = None
        if 'user_info' not in st.session_state:
            st.session_state.user_info = None

    def _get_headers(self) -> Dict:
        """Get headers with authentication token"""
        headers = {"Content-Type": "application/json"}
        if st.session_state.access_token:
            headers["Authorization"] = f"Bearer {st.session_state.access_token}"
        return headers

    def register(self, username: str, email: str, password: str, role: str, full_name: str = None) -> Dict:
        """Register a new user"""
        url = f"{self.base_url}/auth/register"
        data = {
            "username": username,
            "email": email,
            "password": password,
            "role": role,
            "full_name": full_name
        }
        response = requests.post(url, json=data)
        if response.status_code == 201:
            return response.json()
        else:
            raise Exception(f"Registration failed: {response.text}")

    def login(self, username: str, password: str) -> Dict:
        """Login and get access token"""
        url = f"{self.base_url}/auth/token"
        data = {
            "username": username,
            "password": password
        }
        response = requests.post(url, data=data)
        if response.status_code == 200:
            result = response.json()
            st.session_state.access_token = result["access_token"]
            st.session_state.user_info = result["user"]
            return result
        else:
            raise Exception(f"Login failed: {response.text}")

    def get_current_user(self) -> Dict:
        """Get current user information"""
        url = f"{self.base_url}/auth/me"
        response = requests.get(url, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get user info: {response.text}")

    def create_transaction(self, amount: float, description: str, transaction_type: str, 
                          date: datetime, category_id: Optional[int] = None) -> Dict:
        """Create a new transaction"""
        url = f"{self.base_url}/transactions/"
        data = {
            "amount": amount,
            "description": description,
            "transaction_type": transaction_type,
            "date": date.isoformat(),
            "category_id": category_id
        }
        response = requests.post(url, json=data, headers=self._get_headers())
        if response.status_code == 201:
            return response.json()
        else:
            raise Exception(f"Failed to create transaction: {response.text}")

    def get_transactions(self, transaction_type: Optional[str] = None, 
                        start_date: Optional[datetime] = None,
                        end_date: Optional[datetime] = None) -> List[Dict]:
        """Get all transactions"""
        url = f"{self.base_url}/transactions/"
        params = {}
        if transaction_type:
            params["transaction_type"] = transaction_type
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        
        response = requests.get(url, params=params, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get transactions: {response.text}")

    def delete_transaction(self, transaction_id: int) -> bool:
        """Delete a transaction"""
        url = f"{self.base_url}/transactions/{transaction_id}"
        response = requests.delete(url, headers=self._get_headers())
        return response.status_code == 204

    def get_categories(self, transaction_type: Optional[str] = None) -> List[Dict]:
        """Get all categories"""
        url = f"{self.base_url}/categories/"
        params = {}
        if transaction_type:
            params["transaction_type"] = transaction_type
        
        response = requests.get(url, params=params, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get categories: {response.text}")

    def create_budget(self, amount: float, period: str, start_date: datetime, 
                     end_date: datetime, category_id: Optional[int] = None) -> Dict:
        """Create a budget"""
        url = f"{self.base_url}/budgets/"
        data = {
            "amount": amount,
            "period": period,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "category_id": category_id
        }
        response = requests.post(url, json=data, headers=self._get_headers())
        if response.status_code == 201:
            return response.json()
        else:
            raise Exception(f"Failed to create budget: {response.text}")

    def get_budgets(self) -> List[Dict]:
        """Get all budgets"""
        url = f"{self.base_url}/budgets/"
        response = requests.get(url, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get budgets: {response.text}")

    def get_financial_summary(self, period: str = "month") -> Dict:
        """Get financial summary"""
        url = f"{self.base_url}/analytics/summary"
        params = {"period": period}
        response = requests.get(url, params=params, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get summary: {response.text}")

    def get_spending_by_category(self, start_date: Optional[datetime] = None,
                                 end_date: Optional[datetime] = None) -> List[Dict]:
        """Get spending breakdown by category"""
        url = f"{self.base_url}/analytics/spending-by-category"
        params = {}
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        
        response = requests.get(url, params=params, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get spending by category: {response.text}")

    def get_trends(self, period: str = "month") -> Dict:
        """Get financial trends"""
        url = f"{self.base_url}/analytics/trends"
        params = {"period": period}
        response = requests.get(url, params=params, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get trends: {response.text}")

    def predict_spending(self, category: str, next_period: str = "month") -> Dict:
        """Predict future spending"""
        url = f"{self.base_url}/ml/predict-spending"
        params = {"category": category, "next_period": next_period}
        response = requests.post(url, params=params, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to predict spending: {response.text}")

    def auto_categorize(self, description: str, amount: float, transaction_type: str) -> Dict:
        """Auto-categorize a transaction"""
        url = f"{self.base_url}/ml/auto-categorize"
        params = {
            "description": description,
            "amount": amount,
            "transaction_type": transaction_type
        }
        response = requests.post(url, params=params, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to auto-categorize: {response.text}")
