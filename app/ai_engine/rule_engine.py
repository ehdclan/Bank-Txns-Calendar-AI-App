from datetime import datetime
from typing import Dict, Any, List
from ..schemas import TransactionBase

def apply_rules(current_tx: TransactionBase, historical_tx: List[TransactionBase]) -> Dict[str, Any]:
    rules_triggered = []
    confidence = 0.0
    
    current_date = current_tx.transaction_date
    
    # Rule 1: Same day of month pattern
    same_day_count = 0
    for tx in historical_tx:
        tx_date = tx.transaction_date
        if abs(tx_date.day - current_date.day) <= 3:
            same_day_count += 1
    
    if same_day_count >= 2:
        rule_confidence = min(0.8, same_day_count * 0.3)
        rules_triggered.append({
            'rule': 'TemporalPattern',
            'confidence': rule_confidence,
            'explanation': f'User has made {same_day_count} transactions around this day of month'
        })
        confidence = max(confidence, rule_confidence)
    
    # Rule 2: Similar amount pattern
    current_amount = current_tx.amount
    similar_amount_count = 0
    for tx in historical_tx:
        tx_amount = tx.amount
        if tx_amount == 0:
            continue
        amount_ratio = current_amount / tx_amount
        if 0.8 <= amount_ratio <= 1.2:
            similar_amount_count += 1
    
    if similar_amount_count >= 2:
        rule_confidence = min(0.7, similar_amount_count * 0.25)
        rules_triggered.append({
            'rule': 'AmountPattern',
            'confidence': rule_confidence,
            'explanation': f'User has made {similar_amount_count} transactions with similar amounts'
        })
        confidence = max(confidence, rule_confidence)
    
    return {
        'transaction_id': current_tx.transaction_id,
        'rules_triggered': rules_triggered,
        'rule_confidence': confidence,
        'rule_explanation': ' | '.join([r['explanation'] for r in rules_triggered]) if rules_triggered else 'No patterns detected'
    }