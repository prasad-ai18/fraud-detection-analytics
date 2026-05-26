"""
Transaction simulator for testing fraud detection API.
"""
import requests
import json
import random
import time
from datetime import datetime
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pandas as pd


class TransactionSimulator:
    """Generate and send synthetic transactions to the API."""
    
    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url
        self.merchant_categories = ["Electronics", "Travel", "Grocery", "Food", "Clothing"]
        self.base_url = api_url
    
    def generate_transaction(self, fraud_probability: float = 0.05) -> dict:
        """Generate a synthetic transaction."""
        # Determine if this should be fraudulent
        is_fraud = random.random() < fraud_probability
        
        if is_fraud:
            # Fraudulent transaction characteristics
            amount = random.uniform(500, 3000)  # Higher amounts
            transaction_hour = random.choice([2, 3, 4, 5])  # Odd hours
            foreign_transaction = random.choice([0, 1])
            location_mismatch = 1 if random.random() < 0.7 else 0
            device_trust_score = random.randint(0, 40)  # Low trust
            velocity_last_24h = random.randint(5, 20)  # High velocity
        else:
            # Normal transaction
            amount = random.uniform(10, 500)
            transaction_hour = random.randint(8, 20)  # Normal hours
            foreign_transaction = random.choice([0, 1])
            location_mismatch = 0 if random.random() < 0.9 else 1
            device_trust_score = random.randint(50, 100)  # High trust
            velocity_last_24h = random.randint(0, 3)  # Low velocity
        
        transaction = {
            'amount': round(amount, 2),
            'transaction_hour': transaction_hour,
            'merchant_category': random.choice(self.merchant_categories),
            'foreign_transaction': foreign_transaction,
            'location_mismatch': location_mismatch,
            'device_trust_score': device_trust_score,
            'velocity_last_24h': velocity_last_24h,
            'cardholder_age': random.randint(18, 80)
        }
        
        return transaction
    
    def send_prediction_request(self, transaction: dict) -> dict:
        """Send transaction to API for prediction."""
        try:
            response = requests.post(
                f"{self.base_url}/predict",
                json=transaction,
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {'error': str(e)}
    
    def run_simulation(self, num_transactions: int = 100, delay: float = 0.5):
        """Run simulation with synthetic transactions."""
        print(f"\n{'='*80}")
        print(f"FRAUD DETECTION API SIMULATOR")
        print(f"{'='*80}")
        print(f"Target API: {self.base_url}")
        print(f"Transactions to send: {num_transactions}")
        print(f"Delay between requests: {delay}s")
        print(f"{'='*80}\n")
        
        results = {
            'total': 0,
            'fraud_detected': 0,
            'high_risk': 0,
            'medium_risk': 0,
            'low_risk': 0,
            'errors': 0
        }
        
        try:
            for i in range(num_transactions):
                transaction = self.generate_transaction()
                
                print(f"[{i+1}/{num_transactions}] Sending transaction...")
                print(f"  Amount: ${transaction['amount']:.2f}")
                print(f"  Category: {transaction['merchant_category']}")
                print(f"  Hour: {transaction['transaction_hour']}:00")
                
                prediction = self.send_prediction_request(transaction)
                
                if 'error' in prediction:
                    print(f"  ❌ Error: {prediction['error']}\n")
                    results['errors'] += 1
                else:
                    is_fraud = prediction['is_fraud']
                    fraud_prob = prediction['fraud_probability']
                    risk_level = prediction['risk_level']
                    
                    status = "🚨 FRAUD" if is_fraud else "✅ SAFE"
                    print(f"  {status} | Probability: {fraud_prob*100:.2f}% | Risk: {risk_level}\n")
                    
                    results['total'] += 1
                    if is_fraud:
                        results['fraud_detected'] += 1
                    
                    if risk_level == 'High':
                        results['high_risk'] += 1
                    elif risk_level == 'Medium':
                        results['medium_risk'] += 1
                    else:
                        results['low_risk'] += 1
                
                if i < num_transactions - 1:
                    time.sleep(delay)
        
        except KeyboardInterrupt:
            print("\n\nSimulation stopped by user.")
        
        # Print summary
        print(f"\n{'='*80}")
        print(f"SIMULATION RESULTS")
        print(f"{'='*80}")
        print(f"Total Predictions: {results['total']}")
        print(f"Fraud Detected: {results['fraud_detected']} ({results['fraud_detected']/max(results['total'], 1)*100:.1f}%)")
        print(f"High Risk: {results['high_risk']}")
        print(f"Medium Risk: {results['medium_risk']}")
        print(f"Low Risk: {results['low_risk']}")
        print(f"Errors: {results['errors']}")
        print(f"{'='*80}\n")
        
        return results
    
    def send_batch_predictions(self, csv_path: str):
        """Send batch predictions from CSV file."""
        try:
            df = pd.read_csv(csv_path)
            print(f"\n{'='*80}")
            print(f"BATCH PREDICTION SIMULATOR")
            print(f"{'='*80}")
            print(f"Processing {len(df)} transactions from {csv_path}")
            print(f"{'='*80}\n")
            
            transactions = df.to_dict('records')
            
            try:
                response = requests.post(
                    f"{self.base_url}/predict/batch",
                    json={'transactions': transactions},
                    timeout=30
                )
                response.raise_for_status()
                results = response.json()
                
                results_df = pd.DataFrame(results)
                print(results_df.to_string())
                
                return results_df
            
            except requests.exceptions.RequestException as e:
                print(f"Error sending batch predictions: {e}")
                return None
        
        except Exception as e:
            print(f"Error reading CSV: {e}")
            return None


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Fraud Detection API Simulator')
    parser.add_argument('--url', default='http://localhost:8000', help='API base URL')
    parser.add_argument('--transactions', type=int, default=20, help='Number of transactions')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between requests (seconds)')
    parser.add_argument('--batch-csv', help='CSV file for batch predictions')
    
    args = parser.parse_args()
    
    simulator = TransactionSimulator(api_url=args.url)
    
    if args.batch_csv:
        results = simulator.send_batch_predictions(args.batch_csv)
    else:
        results = simulator.run_simulation(
            num_transactions=args.transactions,
            delay=args.delay
        )
