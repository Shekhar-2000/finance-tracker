from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime
from typing import Optional
import re
from app.models import UserRole, TransactionType


# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: UserRole
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password meets requirements:
        - Minimum 8 characters
        - At least one uppercase letter
        - At least one special character
        """
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        
        # Check for special characters (non-alphanumeric, non-space)
        if not re.search(r'[^a-zA-Z0-9\s]', v):
            raise ValueError('Password must contain at least one special character (e.g., !@#$%^&*)')
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "email": "john@example.com",
                "password": "SecurePass123!",
                "role": "salaried",
                "full_name": "John Doe"
            }
        }


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Transaction Schemas
class TransactionBase(BaseModel):
    amount: float
    description: Optional[str] = None
    transaction_type: TransactionType
    date: datetime
    category_id: Optional[int] = None


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    amount: Optional[float] = None
    description: Optional[str] = None
    transaction_type: Optional[TransactionType] = None
    date: Optional[datetime] = None
    category_id: Optional[int] = None


class TransactionResponse(TransactionBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Category Schemas
class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    transaction_type: TransactionType


class CategoryCreate(CategoryBase):
    pass


class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Budget Schemas
class BudgetBase(BaseModel):
    category_id: Optional[int] = None
    amount: float
    period: str
    start_date: datetime
    end_date: datetime


class BudgetCreate(BudgetBase):
    pass


class BudgetResponse(BudgetBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Analytics Schemas
class FinancialSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_savings: float
    period: str


class SpendingByCategory(BaseModel):
    category_name: str
    total_amount: float
    transaction_count: int


# ML Prediction Schemas
class SpendingPrediction(BaseModel):
    predicted_amount: float
    category: str
    confidence: float
    next_period: str


class AnomalyDetection(BaseModel):
    is_anomaly: bool
    anomaly_score: float
    reason: str
