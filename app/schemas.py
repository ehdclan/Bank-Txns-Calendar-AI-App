from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class TransactionBase(BaseModel):
    transaction_id: str
    user_id: str
    sender_id: str
    receiver_id: str
    amount: float
    transaction_date: datetime

class TransactionCreate(TransactionBase):
    pass

class Transaction(TransactionBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class PredictionRequest(BaseModel):
    user_id: str
    transaction: TransactionBase
    historical_transactions: List[TransactionBase]

class PredictionResult(BaseModel):
    user_id: str
    request_id: str
    transaction_id: str
    confidence: float
    is_recurring: bool
    predicted_next_date: Optional[datetime] = None
    explanation: str
    rule_confidence: float
    ml_confidence: float
    final_confidence: float

class UserFeedback(BaseModel):
    prediction_id: int
    user_id: str
    kept: bool

class SuggestedCalendar(BaseModel):
    user_id: str
    predictions: List[PredictionResult]
    generated_at: datetime