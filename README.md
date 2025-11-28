# SMART Predictive Calendar API

A FastAPI-based AI system that predicts recurring financial transactions and generates smart calendars for users. The system analyzes transaction patterns to help users stay ahead of bills, subscriptions, transfers, and savings.

## Features

- **Real-time Pattern Detection**: Analyzes transactions as they occur using combined rule-based and ML approaches
- **Batch Prediction**: Generates monthly suggested calendars with up to 10 predictions per user
- **Multi-engine AI**: Combines rule-based pattern detection with machine learning clustering
- **User Feedback System**: Allows users to Keep or Discard predictions to improve AI accuracy
- **Naira-based Transactions**: Optimized for Nigerian financial patterns and services

## System Architecture

### Core Components

1. **FastAPI Backend**: RESTful API serving prediction endpoints
2. **AI Engine**: 
   - Rule Engine: Business rules for temporal and amount patterns
   - ML Engine: DBSCAN clustering for pattern similarity scoring
   - Decision Engine: Weighted combination of both approaches
3. **SQLite Database**: Local storage for users, transactions, and predictions
4. **Pattern Detection**: Identifies monthly, weekly, and bi-weekly recurring transactions

### Data Flow

```
User Transaction → FastAPI → Database Storage → AI Pattern Detection → Prediction Storage → User Calendar
```

## API Endpoints

### User Management

**Create User**
```bash
POST /api/v1/users?user_id={id}&email={email}
```
```bash
curl -X POST "http://localhost:8000/api/v1/users?user_id=user_001&email=test@example.com"
```

**Get User**
```bash
GET /api/v1/users/{user_id}
```
```bash
curl "http://localhost:8000/api/v1/users/user_001"
```

### Transaction Management

**Create Transaction**
```bash
POST /api/v1/transactions
```
```bash
curl -X POST "http://localhost:8000/api/v1/transactions" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "netflix_jan",
    "user_id": "user_001",
    "sender_id": "user_001",
    "receiver_id": "netflix",
    "amount": 3600.00,
    "transaction_date": "2024-01-15T00:00:00"
  }'
```

### Prediction Endpoints

**Real-time Prediction**
```bash
POST /api/v1/predict-realtime
```
```bash
curl -X POST "http://localhost:8000/api/v1/predict-realtime" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "netflix_may",
    "user_id": "user_001",
    "sender_id": "user_001",
    "receiver_id": "netflix",
    "amount": 3600.00,
    "transaction_date": "2024-05-15T00:00:00"
  }'
```

**Suggested Calendar**
```bash
GET /api/v1/suggested-calendar/{user_id}
```
```bash
curl "http://localhost:8000/api/v1/suggested-calendar/user_001"
```

**Get User Predictions**
```bash
GET /api/v1/predictions/{user_id}
```
```bash
curl "http://localhost:8000/api/v1/predictions/user_001"
```

### Feedback System

**Submit Feedback (Keep/Discard)**
```bash
POST /api/v1/feedback
```
```bash
curl -X POST "http://localhost:8000/api/v1/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "prediction_id": 1,
    "user_id": "user_001",
    "kept": true
  }'
```

## Setup and Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation Steps

1. **Clone and setup environment**:
```bash
git clone <repository>
cd Smart-Calender
python -m venv venv

# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Run the application**:
```bash
python run.py
```

The API will be available at `http://localhost:8000`

### Verify Installation

Check health endpoint:
```bash
curl http://localhost:8000/health
```

Access interactive documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Testing the System

### Quick Test with Sample Data

Run the comprehensive test suite:
```bash
python test.py
```

This will:
- Create 10 test users with Nigerian names
- Generate 3 months of historical transaction data
- Simulate real-time transactions for pattern detection
- Test all prediction endpoints
- Validate the feedback system

### Manual Testing Sequence

1. **Create a user**:
```bash
curl -X POST "http://localhost:8000/api/v1/users?user_id=test_user&email=test@example.com"
```

2. **Create historical transactions** (minimum 2 for pattern detection):
```bash
# First transaction
curl -X POST "http://localhost:8000/api/v1/transactions" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "ikedc_jan",
    "user_id": "test_user",
    "sender_id": "test_user",
    "receiver_id": "IKEDC",
    "amount": 8500.00,
    "transaction_date": "2024-01-25T00:00:00"
  }'

# Second transaction (same pattern)
curl -X POST "http://localhost:8000/api/v1/transactions" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "ikedc_feb",
    "user_id": "test_user",
    "sender_id": "test_user",
    "receiver_id": "IKEDC",
    "amount": 8200.00,
    "transaction_date": "2024-02-24T00:00:00"
  }'
```

3. **Test real-time prediction**:
```bash
curl -X POST "http://localhost:8000/api/v1/predict-realtime" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "ikedc_mar",
    "user_id": "test_user",
    "sender_id": "test_user",
    "receiver_id": "IKEDC",
    "amount": 8600.00,
    "transaction_date": "2024-03-26T00:00:00"
  }'
```

4. **Generate suggested calendar**:
```bash
curl "http://localhost:8000/api/v1/suggested-calendar/test_user"
```

## Supported Transaction Types

The system is optimized for these Nigerian financial patterns:

### Regular Bills
- Electricity: IKEDC, EKEDC, AEDC (₦5,000 - ₦15,000 monthly)
- Water: Lagos Water Corporation
- Toll gates: LCC Lekki Toll

### Subscriptions
- Streaming: Netflix (₦2,900), Showmax (₦2,900), DSTV (₦6,200-₦18,500)
- Music: Spotify (₦1,200), YouTube Premium (₦1,200)

### Telecom Services
- Airtime: MTN, Airtel, Glo, 9mobile (₦1,000 - ₦5,000 weekly)
- Data bundles: Various network data plans

### P2P Transfers
- Inter-user transfers (₦2,000 - ₦50,000)
- Family support payments
- Business transactions

### Other Services
- Transport: Uber, Bolt, LagRide (₦800 - ₦5,000)
- Shopping: Jumia, Konga, Computer Village
- Utility payments

## Pattern Detection Logic

### Rule-based Detection
- **Temporal Patterns**: Same day of month (±3 days)
- **Amount Patterns**: Similar amounts (±20% variation)
- **Frequency Analysis**: Monthly, weekly, bi-weekly patterns

### ML-based Detection
- **DBSCAN Clustering**: Groups similar transactions
- **Feature Analysis**: Day of month, amount ratios, temporal similarity
- **Confidence Scoring**: 0-1 score based on pattern strength

### Decision Engine
- **Weighted Combination**: Rule confidence (60%) + ML confidence (40%)
- **Threshold**: >0.5 confidence for recurring classification
- **Explanation Generation**: Human-readable pattern descriptions

## Response Formats

### Prediction Response
```json
{
  "user_id": "user_001",
  "request_id": "uuid-string",
  "transaction_id": "netflix_apr",
  "confidence": 0.85,
  "is_recurring": true,
  "predicted_next_date": "2024-05-15T00:00:00",
  "explanation": "This appears to be a recurring transaction. User has made 3 transactions around this day of month",
  "rule_confidence": 0.8,
  "ml_confidence": 0.72,
  "final_confidence": 0.8
}
```

### Suggested Calendar Response
```json
{
  "user_id": "user_001",
  "predictions": [
    {
      "receiver": "IKEDC",
      "confidence": 0.85,
      "predicted_next_date": "2024-04-25T00:00:00",
      "explanation": "Monthly electricity bill payment pattern detected",
      "amount": 8500.00,
      "typical_day": 25,
      "pattern_strength": "Strong"
    }
  ],
  "total_receivers_analyzed": 8,
  "recurring_patterns_found": 3,
  "generated_at": "2024-03-20T10:30:00"
}
```

## Error Handling

Common HTTP status codes:
- `200`: Success
- `400`: Bad request (invalid data)
- `404`: Resource not found
- `409`: Duplicate transaction ID
- `500`: Internal server error

## Deployment to Azure

### Production Setup
1. **Containerize application** with Docker
2. **Deploy to Azure Container Instances** or **Azure App Service**
3. **Use Azure SQL Database** instead of SQLite
4. **Configure Azure Service Bus** for async processing
5. **Set up Azure Monitor** for logging and metrics

### Environment Variables
```bash
DATABASE_URL=azure-sql-connection-string
API_HOST=0.0.0.0
API_PORT=80
LOG_LEVEL=info
```

## Development

### Project Structure
```
app/
├── main.py                 # FastAPI application
├── database.py            # Database configuration
├── models.py              # SQLAlchemy models
├── schemas.py             # Pydantic schemas
├── api/
│   └── endpoints.py       # API route handlers
└── ai_engine/
    ├── rule_engine.py     # Rule-based pattern detection
    ├── ml_scorer.py       # ML pattern scoring
    ├── decision_engine.py # Combined decision logic
    ├── feature_engineer.py # Feature extraction
    └── pattern_detector.py # ML pattern detection
```

### Adding New Pattern Types
1. Extend `rule_engine.py` with new business rules
2. Add feature extraction in `feature_engineer.py`
3. Update test data in `test.py`

## Performance Characteristics

- **Pattern Analysis**: < 5 seconds per transaction
- **Accuracy Target**: ≥ 70% pattern detection accuracy
- **Suggestion Limit**: Maximum 10 items per calendar cycle
- **Database**: SQLite for development, Azure SQL for production

## Support

For issues and questions:
1. Check API documentation at `/docs`
2. Review test patterns in `test.py`
3. Validate request formats against schemas in `schemas.py`

## License

This project is developed as part of the Predictive Calendar feature development.