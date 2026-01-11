import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
from typing import List, Dict
from collections import Counter
import re
from app import models


# Simple keyword-based categorization (can be replaced with ML model)
CATEGORY_KEYWORDS = {
    "Food & Dining": ["restaurant", "food", "grocery", "cafe", "dining", "pizza", "burger"],
    "Transportation": ["uber", "taxi", "gas", "fuel", "parking", "metro", "bus", "train"],
    "Shopping": ["amazon", "store", "mall", "shopping", "purchase", "buy"],
    "Bills & Utilities": ["electric", "water", "internet", "phone", "utility", "bill"],
    "Entertainment": ["movie", "cinema", "netflix", "spotify", "game", "entertainment"],
    "Healthcare": ["pharmacy", "doctor", "hospital", "medical", "health"],
    "Salary": ["salary", "paycheck", "income", "wage"],
    "Business Income": ["revenue", "sales", "income", "payment", "invoice"],
    "Investment": ["dividend", "interest", "investment", "return"]
}


def predict_spending(transactions: List[models.Transaction], period: str = "month") -> Dict:
    """
    Predict future spending based on historical transactions
    Uses simple moving average - can be enhanced with time series models
    """
    if not transactions:
        return {"amount": 0.0, "confidence": 0.0}
    
    amounts = [t.amount for t in transactions]
    
    # Simple prediction: average of last 3 months
    if len(amounts) >= 3:
        predicted = np.mean(amounts[-3:])
        confidence = min(0.9, len(amounts) / 10)  # More data = higher confidence
    else:
        predicted = np.mean(amounts)
        confidence = 0.5
    
    # Adjust for period
    if period == "week":
        predicted = predicted / 4
    elif period == "year":
        predicted = predicted * 12
    
    return {
        "amount": float(predicted),
        "confidence": float(confidence)
    }


def detect_anomalies(transaction: models.Transaction, historical: List[models.Transaction]) -> Dict:
    """
    Detect if a transaction is an anomaly using Isolation Forest
    """
    if not historical:
        return {
            "is_anomaly": False,
            "score": 0.0,
            "reason": "Insufficient historical data"
        }
    
    # Prepare features: amount, day of week, day of month
    features = []
    for t in historical + [transaction]:
        features.append([
            t.amount,
            t.date.weekday(),
            t.date.day
        ])
    
    features = np.array(features)
    
    # Use Isolation Forest for anomaly detection
    iso_forest = IsolationForest(contamination=0.1, random_state=42)
    predictions = iso_forest.fit_predict(features)
    scores = iso_forest.score_samples(features)
    
    # The last item is our transaction
    is_anomaly = predictions[-1] == -1
    anomaly_score = float(scores[-1])
    
    reason = "Normal transaction"
    if is_anomaly:
        avg_amount = np.mean([t.amount for t in historical])
        if transaction.amount > avg_amount * 2:
            reason = f"Amount ({transaction.amount}) is significantly higher than average ({avg_amount:.2f})"
        elif transaction.amount < avg_amount * 0.1:
            reason = f"Amount ({transaction.amount}) is significantly lower than average ({avg_amount:.2f})"
        else:
            reason = "Unusual transaction pattern detected"
    
    return {
        "is_anomaly": is_anomaly,
        "score": anomaly_score,
        "reason": reason
    }


def categorize_transaction(
    description: str,
    amount: float,
    transaction_type: str,
    historical: List[models.Transaction],
    db_session
) -> Dict:
    """
    Automatically categorize a transaction based on description and historical patterns
    """
    description_lower = description.lower() if description else ""
    
    # First, check keyword matching
    best_match = None
    best_score = 0
    
    for category_name, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for keyword in keywords if keyword in description_lower)
        if score > best_score:
            best_score = score
            best_match = category_name
    
    # If keyword match found, use it
    if best_match and best_score > 0:
        # Find category in database
        category = db_session.query(models.Category).filter(
            models.Category.name == best_match,
            models.Category.transaction_type == transaction_type
        ).first()
        
        if category:
            return {
                "category": best_match,
                "confidence": min(0.9, best_score / len(CATEGORY_KEYWORDS[best_match])),
                "category_id": category.id
            }
    
    # If no keyword match, use historical pattern
    if historical:
        # Find most common category for similar transactions
        similar_transactions = [
            t for t in historical
            if abs(t.amount - amount) / amount < 0.5  # Within 50% of amount
        ]
        
        if similar_transactions:
            category_counts = Counter()
            for t in similar_transactions:
                if t.category:
                    category_counts[t.category.name] += 1
            
            if category_counts:
                most_common = category_counts.most_common(1)[0]
                category = db_session.query(models.Category).filter(
                    models.Category.name == most_common[0]
                ).first()
                
                if category:
                    return {
                        "category": most_common[0],
                        "confidence": 0.6,
                        "category_id": category.id
                    }
    
    # Default: return None if no match found
    return {
        "category": "Uncategorized",
        "confidence": 0.0,
        "category_id": None
    }
