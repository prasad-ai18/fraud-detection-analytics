"""
Prediction module for making fraud predictions on new transactions.
"""
import pandas as pd
import numpy as np
import joblib
import os
from typing import Dict, Tuple, Union


class FraudPredictor:
    """Load model and make predictions on new transactions."""
    
    def __init__(self, model_path: str = None):
        """Initialize predictor with trained model."""
        if model_path is None:
            model_path = os.path.join(
                os.path.dirname(__file__), '..', 'models', 'fraud_model.pkl'
            )
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found at {model_path}")
        
        self.model_dict = joblib.load(model_path)
        self.model = self.model_dict['model']
        self.scaler = self.model_dict['scaler']
        self.encoders = self.model_dict['encoders']
        
        print(f"Model loaded from {model_path}")
    
    def preprocess_transaction(self, transaction: Dict) -> pd.DataFrame:
        """Preprocess a single transaction for prediction."""
        df = pd.DataFrame([transaction])
        
        # Apply categorical encoding
        for col, encoder in self.encoders.items():
            if col in df.columns:
                df[col] = encoder.transform(df[col].astype(str))
        
        # Remove ID column if present
        if 'transaction_id' in df.columns:
            df = df.drop(columns=['transaction_id'])
        
        # Scale features
        df_scaled = pd.DataFrame(
            self.scaler.transform(df),
            columns=df.columns
        )
        
        return df_scaled
    
    def predict(self, transaction: Dict) -> Dict:
        """
        Predict fraud probability for a single transaction.
        
        Args:
            transaction: Dictionary with transaction features
        
        Returns:
            Dictionary with prediction and risk level
        """
        df_scaled = self.preprocess_transaction(transaction)
        
        # Get prediction
        prediction = self.model.predict(df_scaled)[0]
        
        # Get probability
        if hasattr(self.model, 'predict_proba'):
            proba = self.model.predict_proba(df_scaled)[0]
            fraud_probability = float(proba[1])
        else:
            fraud_probability = float(prediction)
        
        # Determine risk level
        if fraud_probability < 0.3:
            risk_level = 'Low'
        elif fraud_probability < 0.7:
            risk_level = 'Medium'
        else:
            risk_level = 'High'
        
        return {
            'is_fraud': int(prediction),
            'fraud_probability': round(fraud_probability, 4),
            'risk_level': risk_level,
            'non_fraud_probability': round(1 - fraud_probability, 4)
        }
    
    def predict_batch(self, transactions: list) -> pd.DataFrame:
        """
        Predict fraud for multiple transactions.
        
        Args:
            transactions: List of transaction dictionaries
        
        Returns:
            DataFrame with predictions
        """
        df = pd.DataFrame(transactions)
        
        # Store transaction IDs if present
        transaction_ids = df['transaction_id'].values if 'transaction_id' in df.columns else None
        
        # Apply categorical encoding
        for col, encoder in self.encoders.items():
            if col in df.columns:
                df[col] = encoder.transform(df[col].astype(str))
        
        # Remove ID column if present
        if 'transaction_id' in df.columns:
            df = df.drop(columns=['transaction_id'])
        
        # Scale features
        df_scaled = self.scaler.transform(df)
        
        # Get predictions
        predictions = self.model.predict(df_scaled)
        
        # Get probabilities
        if hasattr(self.model, 'predict_proba'):
            probabilities = self.model.predict_proba(df_scaled)[:, 1]
        else:
            probabilities = predictions
        
        # Create results dataframe
        results = pd.DataFrame({
            'is_fraud': predictions,
            'fraud_probability': np.round(probabilities, 4),
            'non_fraud_probability': np.round(1 - probabilities, 4),
        })
        
        # Add transaction IDs if available
        if transaction_ids is not None:
            results.insert(0, 'transaction_id', transaction_ids)
        
        # Add risk level
        results['risk_level'] = results['fraud_probability'].apply(
            lambda x: 'Low' if x < 0.3 else ('Medium' if x < 0.7 else 'High')
        )
        
        return results


def load_predictor(model_path: str = None) -> FraudPredictor:
    """Load and return a FraudPredictor instance."""
    return FraudPredictor(model_path)


if __name__ == "__main__":
    # Test prediction
    predictor = FraudPredictor()
    
    # Example transaction
    example_transaction = {
        'amount': 150.0,
        'transaction_hour': 14,
        'merchant_category': 'Electronics',
        'foreign_transaction': 0,
        'location_mismatch': 0,
        'device_trust_score': 75,
        'velocity_last_24h': 2,
        'cardholder_age': 35
    }
    
    result = predictor.predict(example_transaction)
    print("\nExample Prediction:")
    print(result)
