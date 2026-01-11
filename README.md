# Finance Tracker API

A comprehensive personal finance tracking web application built with FastAPI and Machine Learning. This application enables users to securely record, manage, and analyze their financial transactions through a RESTful API with role-based access control.

## Features

### Core Functionality
- **User Management**: Role-based authentication (Businessman & Salaried users)
- **Transaction Management**: Record income and expenses with categories
- **Budget Tracking**: Set and monitor budgets for different categories
- **Financial Analytics**: View summaries, trends, and spending breakdowns
- **Category Management**: Organize transactions by custom categories

### Machine Learning Features
- **Spending Predictions**: Predict future spending based on historical patterns
- **Anomaly Detection**: Identify unusual transactions using Isolation Forest
- **Auto-Categorization**: Automatically categorize transactions using ML and keyword matching

### Role-Based Dashboards
- **Businessman Profile**: Track business income, expenses, and revenue
- **Salaried Profile**: Monitor salary, personal expenses, and savings

## Tech Stack

- **Backend**: FastAPI
- **Frontend**: Streamlit
- **Database**: SQLite (can be easily switched to PostgreSQL)
- **ML Libraries**: scikit-learn, pandas, numpy
- **Visualization**: Plotly, Matplotlib
- **Authentication**: JWT tokens with OAuth2
- **ORM**: SQLAlchemy

## Project Structure

```
finance tracker_github/
├── app/                        # FastAPI Backend
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── database.py             # Database configuration
│   ├── models.py               # SQLAlchemy models
│   ├── schemas.py              # Pydantic schemas
│   ├── auth.py                 # Authentication utilities
│   ├── ml_models.py            # ML models and predictions
│   └── routers/
│       ├── __init__.py
│       ├── auth.py             # Authentication endpoints
│       ├── transactions.py     # Transaction CRUD operations
│       ├── categories.py       # Category management
│       ├── budgets.py          # Budget management
│       ├── analytics.py        # Financial analytics
│       └── ml_predictions.py   # ML prediction endpoints
├── frontend/                   # Streamlit Frontend
│   ├── __init__.py
│   ├── main.py                 # Main Streamlit app
│   ├── api_client.py           # API client for backend communication
│   └── pages/
│       ├── 1_Dashboard.py      # Financial dashboard
│       ├── 2_Transactions.py   # Transaction management
│       ├── 3_Budgets.py        # Budget management
│       └── 4_ML_Insights.py    # ML insights and predictions
├── scripts/
│   └── init_categories.py      # Initialize default categories
├── requirements.txt
├── .env.example
├── run.py                      # Run FastAPI server
├── run_frontend.py             # Run Streamlit frontend
└── README.md
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the root directory:

```env
DATABASE_URL=sqlite:///./finance_tracker.db
SECRET_KEY=your-secret-key-here-change-in-production
```

### 3. Initialize Default Categories (Optional)

```bash
python scripts/init_categories.py
```

### 4. Run the Backend (FastAPI)

```bash
# Option 1: Using the run script
python run.py

# Option 2: Using uvicorn directly
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### 5. Run the Frontend (Streamlit)

Open a new terminal and run:

```bash
# Option 1: Using the run script
python run_frontend.py

# Option 2: Using streamlit directly
streamlit run frontend/main.py
```

The frontend will be available at `http://localhost:8501`

### 6. Access the Application

- **Frontend UI**: http://localhost:8501 (Recommended - Start here!)
- **API Documentation (Swagger)**: http://localhost:8000/docs
- **API Documentation (ReDoc)**: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/token` - Login and get access token
- `GET /api/auth/me` - Get current user info

### Transactions
- `POST /api/transactions/` - Create a transaction
- `GET /api/transactions/` - Get all transactions (with filters)
- `GET /api/transactions/{id}` - Get specific transaction
- `PUT /api/transactions/{id}` - Update transaction
- `DELETE /api/transactions/{id}` - Delete transaction

### Categories
- `POST /api/categories/` - Create category
- `GET /api/categories/` - Get all categories
- `GET /api/categories/{id}` - Get specific category
- `DELETE /api/categories/{id}` - Delete category

### Budgets
- `POST /api/budgets/` - Create budget
- `GET /api/budgets/` - Get all budgets
- `GET /api/budgets/{id}` - Get specific budget
- `DELETE /api/budgets/{id}` - Delete budget

### Analytics
- `GET /api/analytics/summary` - Get financial summary
- `GET /api/analytics/spending-by-category` - Spending breakdown
- `GET /api/analytics/trends` - Financial trends over time

### Machine Learning
- `POST /api/ml/predict-spending` - Predict future spending
- `POST /api/ml/detect-anomalies` - Detect transaction anomalies
- `POST /api/ml/auto-categorize` - Auto-categorize transaction

## Usage Examples

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword",
    "role": "salaried",
    "full_name": "John Doe"
  }'
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john_doe&password=securepassword"
```

### 3. Create a Transaction

```bash
curl -X POST "http://localhost:8000/api/transactions/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 1500.00,
    "description": "Monthly salary",
    "transaction_type": "income",
    "date": "2024-01-15T00:00:00"
  }'
```

### 4. Get Financial Summary

```bash
curl -X GET "http://localhost:8000/api/analytics/summary?period=month" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Predict Spending

```bash
curl -X POST "http://localhost:8000/api/ml/predict-spending?category=Food%20%26%20Dining&next_period=month" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Machine Learning Models

### 1. Spending Prediction
- Uses historical transaction data
- Implements moving average for predictions
- Adjusts for different time periods (week, month, year)

### 2. Anomaly Detection
- Uses Isolation Forest algorithm
- Analyzes transaction amount, day of week, and day of month
- Flags transactions that deviate significantly from patterns

### 3. Auto-Categorization
- Keyword-based matching for common categories
- Historical pattern analysis for similar transactions
- Confidence scoring for suggestions

## Database Schema

- **Users**: User accounts with role-based access
- **Transactions**: Income and expense records
- **Categories**: Transaction categories
- **Budgets**: Budget allocations by category and period

## Future Enhancements

- [ ] Advanced time series forecasting (ARIMA, LSTM)
- [ ] Budget recommendations using ML
- [ ] Spending pattern visualization
- [ ] Export financial reports (PDF, CSV)
- [ ] Multi-currency support
- [ ] Recurring transaction management
- [ ] Financial goal tracking

## Security Notes

- Change `SECRET_KEY` in production
- Use environment variables for sensitive data
- Implement rate limiting for production
- Use HTTPS in production
- Consider using PostgreSQL for production databases

## License

This project is open source and available for personal and commercial use.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
