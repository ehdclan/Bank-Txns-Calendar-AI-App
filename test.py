"""
Realistic Test Data Generator for SMART Predictive Calendar
Simulates 10 users with realistic Nigerian transaction patterns including P2P transfers
"""

import requests
import json
from datetime import datetime, timedelta
import random
import time

BASE_URL = "http://localhost:8000/api/v1"

# Nigerian first names for realistic user generation
FIRST_NAMES = ["Azeez", "Inioluwa", "Pascal", "Oluwanifemi", "Ebuka", "Ireoluwa", "Jadesola", "Zino", "Wisdom", "Zainab"]
LAST_NAMES = ["Okhamena", "Soetan", "Adoh", "Owolabi", "Harry", "Binuyo", "Adeagbo", "Edemadide", "Otuonyeadike", "Ogunleye"]

# Nigerian services and merchants
SERVICES = {
    "airtime": ["MTN", "Airtel", "Glo", "9mobile"],
    "data": ["MTN_Data", "Airtel_Data", "Glo_Data", "9mobile_Data"],
    "bills": ["IKEDC", "EKEDC", "AEDC", "LCC_Lekki_Toll", "Lagos_Water"],
    "subscriptions": ["Netflix", "Showmax", "DSTV", "Spotify", "YouTube_Premium"],
    "transport": ["Uber", "Bolt", "LagRide", "Danfo_Transport"],
    "shopping": ["Jumia", "Konga", "Slot_NG", "Computer_Village"]
}

def create_users():
    """Create 10 realistic users"""
    print("Creating 10 test users...")
    
    users = []
    for i in range(1, 11):
        first_name = FIRST_NAMES[i-1]
        last_name = LAST_NAMES[i-1]
        user_id = f"user_{i:03d}"
        email = f"{first_name.lower()}.{last_name.lower()}@example.com"
        
        response = requests.post(f"{BASE_URL}/users?user_id={user_id}&email={email}")
        if response.status_code == 200:
            users.append(user_id)
            print(f"Created user: {user_id} ({first_name} {last_name})")
        else:
            print(f"Failed to create user {user_id}: {response.text}")
    
    return users

def create_transaction(transaction_data):
    """Create a single transaction"""
    response = requests.post(
        f"{BASE_URL}/transactions",
        headers={"Content-Type": "application/json"},
        data=json.dumps(transaction_data)
    )
    return response.status_code == 200

def generate_historical_transactions(users):
    """Generate 3 months of historical transaction data for all users"""
    print("\nGenerating historical transactions (3 months)...")
    
    successful_transactions = 0
    end_date = datetime(2025, 11, 30)  # End of historical period
    
    for user_id in users:
        # Each user gets a mix of different transaction types
        user_transactions = []
        
        # Regular bill payments (monthly)
        for service in SERVICES["bills"][:2]:  # 2 regular bills per user
            amount = random.randint(8000, 12000)  # 8,000 - 12,000
            fixed_day = random.randint(10, 25)
            
            
            for month in range(3):  # 3 months of history
                transaction_date = datetime(2025, 8 + month, fixed_day) + timedelta(days=random.randint(-1, 1))
                if transaction_date <= end_date:
                    user_transactions.append({
                        "transaction_id": f"{user_id}_{service}_month{month+1}",
                        "user_id": user_id,
                        "sender_id": user_id,
                        "receiver_id": service,
                        "amount": float(amount + random.randint(-200, 200)),
                        "transaction_date": transaction_date.isoformat()
                    })
        
        # Subscription services (monthly)
        for service in SERVICES["subscriptions"][:2]:  # 2 subscriptions per user
            amount = random.choice([2900, 6200, 18500, 1200])
            fixed_day = random.randint(1, 5)
            
            
            for month in range(3):
                transaction_date = datetime(2025, 8 + month, fixed_day) + timedelta(days=random.randint(0, 2))
                if transaction_date <= end_date:
                    user_transactions.append({
                        "transaction_id": f"{user_id}_{service}_sub{month+1}",
                        "user_id": user_id,
                        "sender_id": user_id,
                        "receiver_id": service,
                        "amount": float(amount),
                        "transaction_date": transaction_date.isoformat()
                    })
        
        # Airtime purchases (weekly)
        for network in SERVICES["airtime"][:2]:
            amount = random.randint(1500, 2500) # Only 2 networks per user
            fixed_weekday = random.randint(0, 6)
            
            for week in range(12):  # 12 weeks from august -  november
                start_date = datetime(2025, 8, 1)
                days_until_weekday = (fixed_weekday - start_date.weekday()) % 7

                first_occurrence = start_date + timedelta(days=days_until_weekday)

                transaction_date = first_occurrence + timedelta(weeks=week) + timedelta(days=random.randint(-1, 1))
                if transaction_date <= end_date and random.random() > 0.2:  # 80% probability
                    user_transactions.append({
                        "transaction_id": f"{user_id}_{network}_airtime_{week}",
                        "user_id": user_id,
                        "sender_id": user_id,
                        "receiver_id": f"{network}_Airtime",
                        "amount": float(amount),
                        "transaction_date": transaction_date.isoformat()
                    })
        
        # P2P transfers to other users (varied frequency)
        other_users = [u for u in users if u != user_id]
        for recipient in random.sample(other_users, min(3, len(other_users))):  # Send to 3 other users
            amount = random.choice([50000, 75000, 100000, 150000])
            fixed_day = random.randint(25, 28)
            
            
            for month in range(3):
                transaction_date = datetime(2025, 8 + month, fixed_day) + timedelta(days=random.randint(-1, 1))
                if transaction_date <= end_date:
                    user_transactions.append({
                        "transaction_id": f"{user_id}_salary_to_{recipient}_month{month+1}",
                        "user_id": user_id,
                        "sender_id": user_id,
                        "receiver_id": recipient,
                        "amount": float(amount),  # Exact same amount each time
                        "transaction_date": transaction_date.isoformat()
                    })
        
        # Random shopping (should NOT be detected as recurring)
        for _ in range(3):  # Only 3 random transactions
            service = random.choice(SERVICES["shopping"])
            amount = random.randint(5000, 50000)  # Wide range
            random_date = datetime(2025, random.randint(1, 3), random.randint(1, 28))
            
            if random_date <= end_date:
                user_transactions.append({
                    "transaction_id": f"{user_id}_{service}_random_{_}",
                    "user_id": user_id,
                    "sender_id": user_id,
                    "receiver_id": service,
                    "amount": float(amount),
                    "transaction_date": random_date.isoformat()
                })
        
        # Create all transactions for this user
        for tx in user_transactions:
            if create_transaction(tx):
                successful_transactions += 1
        
        print(f"Created {len(user_transactions)} historical transactions for {user_id}")
        print(f"  - Monthly bills: {len([t for t in user_transactions if t['receiver_id'] in SERVICES['bills']])}")
        print(f"  - Subscriptions: {len([t for t in user_transactions if t['receiver_id'] in SERVICES['subscriptions']])}")
        print(f"  - Airtime: {len([t for t in user_transactions if 'Airtime' in t['receiver_id']])}")
        print(f"  - P2P transfers: {len([t for t in user_transactions if t['receiver_id'] in users])}")
        print(f"  - Random: {len([t for t in user_transactions if t['receiver_id'] in SERVICES['shopping']])}")
    
    print(f"Total historical transactions created: {successful_transactions}")
    return successful_transactions

def simulate_real_time_transactions(users):
    """Simulate real-time transactions for August 2025 and test real-time prediction"""
    print("\nSimulating real-time transactions for August 2025...")
    
    real_time_transactions = []
    august_start = datetime(2025, 8, 1)

    for user_id in users:

        # Get user's existing transactions to continue patterns
        # In a real system, we'd query the database, but for testing we'll simulate
        
        # CONTINUE PATTERN 1: Monthly bills (same services, similar dates)
        for service in SERVICES["bills"][:2]:
            amount = random.randint(8000, 12000)
            fixed_day = random.randint(10, 25)  # Same logic as historical
            
            transaction_date = datetime(2024, 8, fixed_day) + timedelta(days=random.randint(-1, 1))
            
            real_time_transactions.append({
                "transaction_id": f"{user_id}_{service}_april",
                "user_id": user_id,
                "sender_id": user_id,
                "receiver_id": service,
                "amount": float(amount + random.randint(-200, 200)),
                "transaction_date": transaction_date.isoformat()
            })
        
        # CONTINUE PATTERN 2: Monthly subscriptions
        for service in SERVICES["subscriptions"][:2]:
            exact_amount = random.choice([2900, 6200, 18500, 1200])
            fixed_day = random.randint(1, 5)
            
            transaction_date = datetime(2024, 8, fixed_day) + timedelta(days=random.randint(0, 2))
            
            real_time_transactions.append({
                "transaction_id": f"{user_id}_{service}_april",
                "user_id": user_id,
                "sender_id": user_id,
                "receiver_id": service,
                "amount": float(exact_amount),
                "transaction_date": transaction_date.isoformat()
            })
        
        # CONTINUE PATTERN 3: Weekly airtime
        for network in SERVICES["airtime"][:2]:
            amount = random.randint(1500, 2500)
            # Continue weekly pattern into April
            transaction_date = august_start + timedelta(days=random.randint(0, 6))
            
            real_time_transactions.append({
                "transaction_id": f"{user_id}_{network}_april_week1",
                "user_id": user_id,
                "sender_id": user_id,
                "receiver_id": f"{network}_Airtime",
                "amount": float(amount),
                "transaction_date": transaction_date.isoformat()
            })
        
        # ADD 1-2 random transactions (should NOT be detected as recurring)
        for i in range(random.randint(1, 2)):
            service = random.choice(SERVICES["shopping"] + SERVICES["transport"])
            amount = random.randint(1000, 30000)
            random_date = august_start + timedelta(days=random.randint(0, 29))
            
            real_time_transactions.append({
                "transaction_id": f"{user_id}_random_april_{i}",
                "user_id": user_id,
                "sender_id": user_id,
                "receiver_id": service,
                "amount": float(amount),
                "transaction_date": random_date.isoformat()
            })
    
    # Process real-time transactions and get predictions
    prediction_results = []
    print(f"\nTesting {len(real_time_transactions)} real-time transactions...")
    
    for tx in real_time_transactions:
        # First create the transaction
        if create_transaction(tx):
            # Then get real-time prediction
            response = requests.post(
                f"{BASE_URL}/predict-realtime",
                headers={"Content-Type": "application/json"},
                data=json.dumps(tx)
            )
            
            if response.status_code == 200:
                prediction = response.json()
                prediction_results.append(prediction)
                
                # Color code the results for easy reading
                status = "RECURRING" if prediction['is_recurring'] else "NOT RECURRING"
                confidence_color = "STRONG" if prediction['confidence'] > 0.7 else "MEDIUM" if prediction['confidence'] > 0.5 else "WEAK"
                
                print(f"{confidence_color} {tx['user_id']} -> {tx['receiver_id']}: {status} (conf: {prediction['confidence']:.2f})")
                
                if prediction['is_recurring']:
                    print(f"   Explanation: {prediction['explanation']}")
            else:
                print(f"Prediction failed for {tx['transaction_id']}: {response.text}")
        
        # Small delay to simulate real-time processing
        time.sleep(0.1)
    
    return prediction_results

def test_suggested_calendar(users):
    """Test suggested calendar endpoint for all users"""
    print("\nTesting suggested calendar for all users...")
    
    calendar_results = {}
    for user_id in users:
        response = requests.get(f"{BASE_URL}/suggested-calendar/{user_id}")
        
        if response.status_code == 200:
            calendar_data = response.json()
            calendar_results[user_id] = calendar_data
            
            print(f"\nSuggested Calendar for {user_id}:")
            print(f"Found {len(calendar_data.get('predictions', []))} recurring patterns")
            
            for prediction in calendar_data.get('predictions', []):
                print(f"  - {prediction['receiver']}: {prediction['confidence']:.2f} confidence")
                print(f"    Explanation: {prediction['explanation']}")
                print(f"    Predicted next: {prediction.get('predicted_next_date', 'N/A')}")
        else:
            print(f"Failed to get calendar for {user_id}: {response.text}")
    
    return calendar_results

def test_feedback_system(calendar_results):
    """Test the feedback system (Keep/Discard) for predictions"""
    print("\nTesting feedback system...")
    
    # Get some predictions to provide feedback on
    feedback_responses = []
    for user_id, calendar_data in calendar_results.items():
        predictions = calendar_data.get('predictions', [])
        
        if predictions:
            # Take the first prediction for feedback testing
            prediction = predictions[0]
            
            # We need the prediction ID from database - in real system, this would come from the prediction storage
            # For testing, we'll simulate getting prediction IDs
            response = requests.get(f"{BASE_URL}/predictions/{user_id}")
            if response.status_code == 200:
                user_predictions = response.json()
                if user_predictions:
                    prediction_id = user_predictions[0]['id']  # Assuming the endpoint returns prediction IDs
                    
                    # Simulate user feedback (randomly choose Keep or Discard)
                    keep_decision = random.choice([True, False])
                    
                    feedback_data = {
                        "prediction_id": prediction_id,
                        "user_id": user_id,
                        "kept": keep_decision
                    }
                    
                    response = requests.post(
                        f"{BASE_URL}/feedback",
                        headers={"Content-Type": "application/json"},
                        data=json.dumps(feedback_data)
                    )
                    
                    if response.status_code == 200:
                        feedback_responses.append({
                            "user_id": user_id,
                            "prediction_id": prediction_id,
                            "kept": keep_decision,
                            "response": response.json()
                        })
                        print(f"Feedback submitted for {user_id}: {'KEPT' if keep_decision else 'DISCARDED'}")
    
    return feedback_responses

def generate_test_report(users, historical_count, real_time_results, calendar_results, feedback_results):
    """Generate a comprehensive test report"""
    print("\n" + "="*60)
    print("TEST EXECUTION REPORT")
    print("="*60)
    
    print(f"Users created: {len(users)}")
    print(f"Historical transactions: {historical_count}")
    print(f"Real-time transactions processed: {len(real_time_results)}")
    
    recurring_count = sum(1 for result in real_time_results if result['is_recurring'])
    print(f"Recurring patterns detected: {recurring_count}/{len(real_time_results)}")
    
    total_predictions = sum(len(data.get('predictions', [])) for data in calendar_results.values())
    print(f"Total calendar predictions across all users: {total_predictions}")
    
    print(f"Feedback submissions: {len(feedback_results)}")
    
    print("\nUser-wise calendar summary:")
    for user_id, calendar_data in calendar_results.items():
        predictions = calendar_data.get('predictions', [])
        if predictions:
            avg_confidence = sum(p['confidence'] for p in predictions) / len(predictions)
            print(f"  {user_id}: {len(predictions)} predictions, avg confidence: {avg_confidence:.2f}")

def main():
    """Main test execution function"""
    print("SMART Predictive Calendar - Comprehensive Test Suite")
    print("Starting test execution...")
    
    try:
        # Step 1: Create users
        users = create_users()
        if not users:
            print("Failed to create users. Exiting.")
            return
        
        # Step 2: Generate historical data
        historical_count = generate_historical_transactions(users)
        
        # Step 3: Simulate real-time transactions and predictions
        real_time_results = simulate_real_time_transactions(users)
        
        # Step 4: Test suggested calendar for all users
        calendar_results = test_suggested_calendar(users)
        
        # Step 5: Test feedback system (requires predictions endpoint)
        feedback_results = test_feedback_system(calendar_results)
        
        # Step 6: Generate test report
        generate_test_report(users, historical_count, real_time_results, calendar_results, feedback_results)
        
        print("\nTest execution completed successfully!")
        
    except Exception as e:
        print(f"Test execution failed with error: {str(e)}")

if __name__ == "__main__":
    main()