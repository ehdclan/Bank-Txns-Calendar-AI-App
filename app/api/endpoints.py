from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid
from datetime import datetime, timedelta
from sqlalchemy.exc import IntegrityError

from .. import database, models, schemas
from ..ai_engine import rule_engine, ml_scorer, decision_engine

router = APIRouter()

@router.post("/users")
async def create_user(
    user_id: str,
    email: str,
    db: Session = Depends(database.get_db)
):
    try:
        existing_user = db.query(models.User).filter(
            models.User.user_id == user_id
        ).first()

        if existing_user:
            return {"message": "User already exists", "user": existing_user}

        db_user = models.User(
            user_id=user_id,
            email=email
        )

        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        return {
            "message": "User created successfully",
            "user_id": db_user.user_id,
            "email": db_user.email
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="User creation failed")

@router.get("/users/{user_id}")
async def get_user(user_id: str, db: Session = Depends(database.get_db)):
    """Get user by ID"""
    user = db.query(models.User).filter(models.User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/predict-realtime")
async def predict_realtime(
    transaction: schemas.TransactionCreate,
    db: Session = Depends(database.get_db)
):
    try:
        user = db.query(models.User).filter(models.User.user_id == transaction.user_id).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found. Please create user first.")

        # Get user's historical transations from database
        historical_tx = db.query(models.Transaction).filter(
            models.Transaction.user_id == transaction.user_id,
            models.Transaction.receiver_id == transaction.receiver_id
        ).order_by(models.Transaction.transaction_date.desc()).limit(12).all()

        print(f"Found {len(historical_tx)} historical transactions for {transaction.receiver_id}")

        if len(historical_tx) < 1:
            # Return a default prediction with low confidence
            return schemas.PredictionResult(
                user_id=transaction.user_id,
                request_id=str(uuid.uuid4()),
                transaction_id=transaction.transaction_id,
                confidence=0.0,
                is_recurring=False,
                predicted_next_date=None,
                explanation="Insufficient historical data for pattern detection",
                rule_confidence=0.0,
                ml_confidence=0.0,
                final_confidence=0.0
            )

        historical_tx_base = [
            schemas.TransactionBase(
                transaction_id=tx.transaction_id,
                user_id=tx.user_id,
                sender_id=tx.sender_id,
                receiver_id=tx.receiver_id,
                amount=tx.amount,
                transaction_date=tx.transaction_date
            ) for tx in historical_tx
        ]

        current_tx_base = schemas.TransactionBase(
            transaction_id=transaction.transaction_id,
            user_id=transaction.user_id,
            sender_id=transaction.sender_id,
            receiver_id=transaction.receiver_id,
            amount=transaction.amount,
            transaction_date=transaction.transaction_date
        )

        request_id = str(uuid.uuid4())

        rule_result = rule_engine.apply_rules(
            current_tx_base, 
            historical_tx_base
        )

        ml_result = ml_scorer.calculate_ml_score(
            current_tx_base, 
            historical_tx_base
        )

        decision_result = decision_engine.make_decision(rule_result, ml_result)

        db_prediction = models.Prediction(
            user_id=transaction.user_id,
            request_id=request_id,
            transaction_id=transaction.transaction_id,
            confidence=decision_result["final_confidence"],
            is_recurring=decision_result["is_recurring"],
            predicted_next_date=decision_result["predicted_next_date"],
            explanation=decision_result["explanation"],
            rule_confidence=decision_result["rule_confidence"],
            ml_confidence=decision_result["ml_confidence"],
            final_confidence=decision_result["final_confidence"]
        )

        db.add(db_prediction)
        db.commit()
        db.refresh(db_prediction)

        return schemas.PredictionResult(
            user_id=transaction.user_id,
            request_id=request_id,
            transaction_id=transaction.transaction_id,
            confidence=decision_result['final_confidence'],
            is_recurring=decision_result['is_recurring'],
            predicted_next_date=decision_result['predicted_next_date'],
            explanation=decision_result['explanation'],
            rule_confidence=decision_result['rule_confidence'],
            ml_confidence=decision_result['ml_confidence'],
            final_confidence=decision_result['final_confidence']
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
    
@router.get("/suggested-calendar/{user_id}")
async def get_suggested_calender(user_id: str, db: Session = Depends(database.get_db)):
    try:
        user = db.query(models.User).filter(models.User.user_id == user_id).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found. Please create user first.")

        # Get user's recent transactions (last 4 months)
        three_months_ago = datetime.utcnow() - timedelta(days=120)

        user_transactions = db.query(models.Transaction).filter(
            models.Transaction.user_id == user_id,
            models.Transaction.transaction_date >= three_months_ago
        ).all()

        if not user_transactions:
                return {
                    "user_id": user_id, 
                    "predictions": [], 
                    "message": "No transactions found for analysis",
                    "generated_at": datetime.utcnow().isoformat()
                }

        # Group by receiver to find recurring patterns
        predictions = []
        receivers = set(tx.receiver_id for tx in user_transactions)

        print(f"Analyzing {len(receivers)} receivers for user {user_id}")

        for receiver in receivers:
            receiver_tx = [tx for tx in user_transactions if tx.receiver_id == receiver]

            # We need at least 2 transactions to detect pattern
            if len(receiver_tx) >= 2:
                receiver_tx.sort(key=lambda x: x.transaction_date, reverse=True)
                # we would use most recent as "current transaction", older ones as historical
                current_tx = receiver_tx[0]
                historical_tx = receiver_tx[1:]

                current_tx_base = schemas.TransactionBase(
                    transaction_id=current_tx.transaction_id,
                    user_id=current_tx.user_id,
                    sender_id=current_tx.sender_id,
                    receiver_id=current_tx.receiver_id,
                    amount=current_tx.amount,
                    transaction_date=current_tx.transaction_date
                )

                historical_tx_base = [
                    schemas.TransactionBase(
                        transaction_id=tx.transaction_id,
                        user_id=tx.user_id,
                        sender_id=tx.sender_id,
                        receiver_id=tx.receiver_id,
                        amount=tx.amount,
                        transaction_date=tx.transaction_date
                    ) for tx in historical_tx
                ]

                rule_result = rule_engine.apply_rules(current_tx_base, historical_tx_base)
                ml_result = ml_scorer.calculate_ml_score(current_tx_base, historical_tx_base)
                decision_result = decision_engine.make_decision(rule_result, ml_result)

                if decision_result["is_recurring"]:
                    request_id = str(uuid.uuid4())
                    db_prediction = models.Prediction(
                        user_id=user_id,
                        request_id=request_id,
                        transaction_id=current_tx.transaction_id,
                        confidence=decision_result["final_confidence"],
                        is_recurring=decision_result["is_recurring"],
                        predicted_next_date=decision_result["predicted_next_date"],

                        explanation=decision_result["explanation"],
                        rule_confidence=decision_result["rule_confidence"],
                        ml_confidence=decision_result["ml_confidence"],
                        final_confidence=decision_result["final_confidence"]
                    )
                    db.add(db_prediction)
                    
                    predictions.append({
                        "receiver": receiver,
                        "confidence": decision_result["final_confidence"],
                        "predicted_next_date": decision_result["predicted_next_date"],

                        "explanation": decision_result["explanation"],
                        "amount": current_tx.amount,
                        "typical_day": current_tx.transaction_date.day,
                        "pattern_strength": "Strong" if decision_result["final_confidence"] > 0.7 else "Moderate"
                    })

        
        db.commit()

        # Return top 10 predictions as per PRD
        predictions.sort(key=lambda x: x["confidence"], reverse=True)
        top_predictions = predictions[:10]

        return {
            "user_id": user_id,
            "predictions": top_predictions,
            "total_receivers_analyzed": len(receivers),
            "recurring_patterns_found": len(top_predictions),
            "generated_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Calendar generation failed: {str(e)}")

@router.get("/predictions/{user_id}")
async def get_user_predictions(user_id: str, db: Session = Depends(database.get_db)):
    """Get predictions for a user (needed for feedback system)"""
    predictions = db.query(models.Prediction).filter(
        models.Prediction.user_id == user_id
    ).order_by(models.Prediction.created_at.desc()).limit(20).all()
    
    return predictions

@router.post("/feedback")
async def submit_feedback(
    feedback: schemas.UserFeedback,
    db: Session = Depends(database.get_db)
):
    """Submit user feedback for predictions (Keep/Discard)"""
    try:
        # Verify prediction exists
        prediction = db.query(models.Prediction).filter(
            models.Prediction.id == feedback.prediction_id,
            models.Prediction.user_id == feedback.user_id
        ).first()
        
        if not prediction:
            raise HTTPException(status_code=404, detail="Prediction not found")
        
        # Store feedback
        db_feedback = models.UserFeedback(
            prediction_id=feedback.prediction_id,
            user_id=feedback.user_id,
            kept=feedback.kept
        )
        
        db.add(db_feedback)
        db.commit()
        
        # In a real system, we would update AI models based on feedback here
        print(f"User {feedback.user_id} {'KEPT' if feedback.kept else 'DISCARDED'} prediction {feedback.prediction_id}")
        
        return {"message": "Feedback recorded successfully", "action": "kept" if feedback.kept else "discarded"}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Feedback submission failed: {str(e)}")

@router.get("/suggestions/{user_id}")
async def get_suggestions(
    user_id: str,
    db: Session = Depends(database.get_db)
):
    # Get recent predictions for user
    predictions = db.query(models.Prediction).filter(
        models.Prediction.user_id == user_id,
        models.Prediction.is_recurring == True
    ).order_by(models.Prediction.created_at.desc()).limit(10).all()
    
    return {
        "user_id": user_id,
        "predictions": predictions,
        "generated_at": datetime.utcnow()
    }

@router.post("/transactions")
async def create_transaction(
    transaction: schemas.TransactionCreate,
    db: Session = Depends(database.get_db)
):
    try:
        # Check if transaction already exists
        existing_tx = db.query(models.Transaction).filter(
            models.Transaction.transaction_id == transaction.transaction_id
        ).first()
        
        if existing_tx:
            return {"message": "Transaction already exists", "transaction": existing_tx}
        
        # Store transaction in database
        db_transaction = models.Transaction(
            transaction_id=transaction.transaction_id,
            user_id=transaction.user_id,
            sender_id=transaction.sender_id,
            receiver_id=transaction.receiver_id,
            amount=transaction.amount,
            transaction_date=transaction.transaction_date
        )
        
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        
        return db_transaction
        
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Transaction ID already exists")