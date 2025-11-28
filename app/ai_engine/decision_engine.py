from datetime import datetime, timedelta
from typing import Dict

def make_decision(rule_result: Dict, ml_result: Dict) -> Dict:
    rule_confidence = rule_result.get('rule_confidence', 0.0)
    ml_confidence = ml_result.get('ml_confidence', 0.0)
    
    # Decision logic: Use highest confidence with weighted combination
    final_confidence = max(rule_confidence, ml_confidence, 
                          (rule_confidence * 0.6 + ml_confidence * 0.4))
    
    is_recurring = final_confidence > 0.5
    
    # Generate predicted next date (30 days from current transaction)
    predicted_next_date = None
    if is_recurring:
        predicted_next_date = datetime.utcnow() + timedelta(days=30)
    
    explanation = generate_explanation(rule_result, ml_result, final_confidence)
    
    return {
        'transaction_id': rule_result['transaction_id'],
        'final_confidence': final_confidence,
        'is_recurring': is_recurring,
        'predicted_next_date': predicted_next_date,
        'explanation': explanation,
        'rule_confidence': rule_confidence,
        'ml_confidence': ml_confidence
    }

def generate_explanation(rule_result: Dict, ml_result: Dict, confidence: float) -> str:
    explanations = []
    
    if rule_result.get('rule_explanation'):
        explanations.append(rule_result['rule_explanation'])
    
    if ml_result.get('ml_explanation') and ml_result['ml_confidence'] > 0.3:
        explanations.append(ml_result['ml_explanation'])
    
    if explanations:
        base_explanation = "This appears to be a recurring transaction. "
        return base_explanation + " | ".join(explanations)
    else:
        return "No strong pattern detected."