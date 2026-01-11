from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from app import models, schemas
from app.database import get_db
from app.auth import get_current_user
from app.ml_models import predict_spending, detect_anomalies, categorize_transaction

router = APIRouter()


@router.post("/predict-spending", response_model=schemas.SpendingPrediction)
def predict_future_spending(
    category: str,
    next_period: str = "month",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Predict future spending for a category using ML"""
    # Get historical data for the category
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=365)  # Last year
    
    transactions = db.query(models.Transaction).join(models.Category).filter(
        models.Transaction.user_id == current_user.id,
        models.Category.name == category,
        models.Transaction.transaction_type == models.TransactionType.EXPENSE,
        models.Transaction.date >= start_date,
        models.Transaction.date <= end_date
    ).all()
    
    if not transactions:
        raise HTTPException(
            status_code=404,
            detail=f"No historical data found for category: {category}"
        )
    
    # Use ML model to predict
    prediction = predict_spending(transactions, next_period)
    
    return schemas.SpendingPrediction(
        predicted_amount=prediction["amount"],
        category=category,
        confidence=prediction["confidence"],
        next_period=next_period
    )


@router.post("/detect-anomalies", response_model=schemas.AnomalyDetection)
def detect_spending_anomalies(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Detect if a transaction is an anomaly using ML"""
    transaction = db.query(models.Transaction).filter(
        models.Transaction.id == transaction_id,
        models.Transaction.user_id == current_user.id
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Get user's historical transactions for comparison
    historical = db.query(models.Transaction).filter(
        models.Transaction.user_id == current_user.id,
        models.Transaction.transaction_type == transaction.transaction_type,
        models.Transaction.id != transaction_id
    ).all()
    
    anomaly_result = detect_anomalies(transaction, historical)
    
    return schemas.AnomalyDetection(
        is_anomaly=anomaly_result["is_anomaly"],
        anomaly_score=anomaly_result["score"],
        reason=anomaly_result["reason"]
    )


@router.post("/auto-categorize")
def auto_categorize_transaction(
    description: str,
    amount: float,
    transaction_type: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Automatically categorize a transaction using ML"""
    # Get user's historical transactions for training context
    historical = db.query(models.Transaction).filter(
        models.Transaction.user_id == current_user.id
    ).all()
    
    suggested_category = categorize_transaction(description, amount, transaction_type, historical, db)
    
    return {
        "suggested_category": suggested_category["category"],
        "confidence": suggested_category["confidence"],
        "category_id": suggested_category.get("category_id")
    }
