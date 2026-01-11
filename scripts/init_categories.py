"""
Script to initialize default categories in the database
Run this after setting up the database to populate default categories
"""

from app.database import SessionLocal
from app.models import Category, TransactionType

default_categories = [
    # Income Categories
    {"name": "Salary", "description": "Monthly salary income", "transaction_type": TransactionType.INCOME},
    {"name": "Business Income", "description": "Business revenue and sales", "transaction_type": TransactionType.INCOME},
    {"name": "Investment", "description": "Investment returns and dividends", "transaction_type": TransactionType.INCOME},
    {"name": "Freelance", "description": "Freelance work income", "transaction_type": TransactionType.INCOME},
    {"name": "Other Income", "description": "Other sources of income", "transaction_type": TransactionType.INCOME},
    
    # Expense Categories
    {"name": "Food & Dining", "description": "Restaurants, groceries, and food", "transaction_type": TransactionType.EXPENSE},
    {"name": "Transportation", "description": "Gas, parking, public transport", "transaction_type": TransactionType.EXPENSE},
    {"name": "Shopping", "description": "General shopping and purchases", "transaction_type": TransactionType.EXPENSE},
    {"name": "Bills & Utilities", "description": "Electricity, water, internet, phone", "transaction_type": TransactionType.EXPENSE},
    {"name": "Entertainment", "description": "Movies, games, subscriptions", "transaction_type": TransactionType.EXPENSE},
    {"name": "Healthcare", "description": "Medical expenses and pharmacy", "transaction_type": TransactionType.EXPENSE},
    {"name": "Education", "description": "Courses, books, training", "transaction_type": TransactionType.EXPENSE},
    {"name": "Travel", "description": "Travel and vacation expenses", "transaction_type": TransactionType.EXPENSE},
    {"name": "Rent/Mortgage", "description": "Housing payments", "transaction_type": TransactionType.EXPENSE},
    {"name": "Insurance", "description": "Insurance premiums", "transaction_type": TransactionType.EXPENSE},
    {"name": "Other Expenses", "description": "Miscellaneous expenses", "transaction_type": TransactionType.EXPENSE},
]


def init_categories():
    db = SessionLocal()
    try:
        for cat_data in default_categories:
            # Check if category already exists
            existing = db.query(Category).filter(Category.name == cat_data["name"]).first()
            if not existing:
                category = Category(**cat_data)
                db.add(category)
                print(f"Created category: {cat_data['name']}")
            else:
                print(f"Category already exists: {cat_data['name']}")
        
        db.commit()
        print("\nCategories initialized successfully!")
    except Exception as e:
        db.rollback()
        print(f"Error initializing categories: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    init_categories()
