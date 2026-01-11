from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import datetime, timedelta
from app import models, schemas
from app.database import get_db
from app.auth import get_current_user

router = APIRouter()


@router.get("/summary", response_model=schemas.FinancialSummary)
def get_financial_summary(
    period: str = "month",  # month, week, year
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Get financial summary (income, expenses, savings) for a period"""
    # Set default date range based on period
    if not start_date or not end_date:
        end_date = datetime.utcnow()
        if period == "week":
            start_date = end_date - timedelta(days=7)
        elif period == "month":
            start_date = end_date - timedelta(days=30)
        elif period == "year":
            start_date = end_date - timedelta(days=365)
        else:
            start_date = end_date - timedelta(days=30)

    # Calculate total income
    total_income = db.query(func.sum(models.Transaction.amount)).filter(
        and_(
            models.Transaction.user_id == current_user.id,
            models.Transaction.transaction_type == models.TransactionType.INCOME,
            models.Transaction.date >= start_date,
            models.Transaction.date <= end_date
        )
    ).scalar() or 0.0

    # Calculate total expenses
    total_expenses = db.query(func.sum(models.Transaction.amount)).filter(
        and_(
            models.Transaction.user_id == current_user.id,
            models.Transaction.transaction_type == models.TransactionType.EXPENSE,
            models.Transaction.date >= start_date,
            models.Transaction.date <= end_date
        )
    ).scalar() or 0.0

    net_savings = total_income - total_expenses

    return schemas.FinancialSummary(
        total_income=float(total_income),
        total_expenses=float(total_expenses),
        net_savings=float(net_savings),
        period=period
    )


@router.get("/spending-by-category", response_model=List[schemas.SpendingByCategory])
def get_spending_by_category(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Get spending breakdown by category"""
    if not start_date or not end_date:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=30)

    results = db.query(
        models.Category.name,
        func.sum(models.Transaction.amount).label('total_amount'),
        func.count(models.Transaction.id).label('transaction_count')
    ).join(
        models.Transaction,
        models.Transaction.category_id == models.Category.id
    ).filter(
        and_(
            models.Transaction.user_id == current_user.id,
            models.Transaction.transaction_type == models.TransactionType.EXPENSE,
            models.Transaction.date >= start_date,
            models.Transaction.date <= end_date
        )
    ).group_by(models.Category.name).all()

    return [
        schemas.SpendingByCategory(
            category_name=row.name,
            total_amount=float(row.total_amount),
            transaction_count=row.transaction_count
        )
        for row in results
    ]


@router.get("/trends")
def get_financial_trends(
    period: str = "month",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Get financial trends over time"""
    # This would return data for visualization
    # For now, return monthly breakdown
    end_date = datetime.utcnow()
    
    if period == "month":
        months = []
        for i in range(6):  # Last 6 months
            month_start = (end_date - timedelta(days=30*i)).replace(day=1)
            month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            
            income = db.query(func.sum(models.Transaction.amount)).filter(
                and_(
                    models.Transaction.user_id == current_user.id,
                    models.Transaction.transaction_type == models.TransactionType.INCOME,
                    models.Transaction.date >= month_start,
                    models.Transaction.date <= month_end
                )
            ).scalar() or 0.0
            
            expenses = db.query(func.sum(models.Transaction.amount)).filter(
                and_(
                    models.Transaction.user_id == current_user.id,
                    models.Transaction.transaction_type == models.TransactionType.EXPENSE,
                    models.Transaction.date >= month_start,
                    models.Transaction.date <= month_end
                )
            ).scalar() or 0.0
            
            months.append({
                "period": month_start.strftime("%Y-%m"),
                "income": float(income),
                "expenses": float(expenses),
                "savings": float(income - expenses)
            })
        
        return {"trends": months[::-1]}  # Reverse to show oldest first
    
    return {"message": "Trend analysis for period: " + period}
