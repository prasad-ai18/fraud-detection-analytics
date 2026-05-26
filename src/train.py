"""
Model training module for fraud detection.
"""
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import joblib
import os
from preprocess import load_data, analyze_data, preprocess_data


def train_models(X_train, X_test, y_train, y_test):
    """Train multiple models and compare performance."""
    
    models = {
        'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
        'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42)
    }
    
    results = {}
    trained_models = {}
    
    print("\n" + "="*80)
    print("MODEL TRAINING AND EVALUATION")
    print("="*80)
    
    for name, model in models.items():
        print(f"\nTraining {name}...")
        model.fit(X_train, y_train)
        
        # Predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
        
        # Metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        cm = confusion_matrix(y_test, y_pred)
        
        results[name] = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'confusion_matrix': cm,
            'predictions': y_pred,
            'probabilities': y_pred_proba
        }
        
        trained_models[name] = model
        
        print(f"\n{name} Results:")
        print(f"  Accuracy:  {accuracy:.4f}")
        print(f"  Precision: {precision:.4f}")
        print(f"  Recall:    {recall:.4f}")
        print(f"  F1-Score:  {f1:.4f}")
        print(f"  Confusion Matrix:\n{cm}")
    
    return results, trained_models


def select_best_model(results, trained_models):
    """Select best model based on F1 score."""
    best_model_name = max(results.keys(), key=lambda x: results[x]['f1_score'])
    best_model = trained_models[best_model_name]
    best_f1 = results[best_model_name]['f1_score']
    
    print("\n" + "="*80)
    print(f"BEST MODEL: {best_model_name} (F1-Score: {best_f1:.4f})")
    print("="*80)
    
    return best_model_name, best_model


def save_model(model, scaler, encoders, model_path: str):
    """Save trained model, scaler, and encoders."""
    os.makedirs(os.path.dirname(model_path) or '.', exist_ok=True)
    
    model_dict = {
        'model': model,
        'scaler': scaler,
        'encoders': encoders
    }
    
    joblib.dump(model_dict, model_path)
    print(f"\nModel saved to {model_path}")


def main():
    """Main training pipeline."""
    # Load and preprocess data
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'credit_card_fraud_10k.csv')
    df = load_data(csv_path)
    
    # Analyze data
    analysis = analyze_data(df)
    target_column = analysis.get('target_column', 'is_fraud')
    print(f"\nTarget column detected: {target_column}")
    print(f"Fraud percentage: {analysis['class_ratio']:.2f}%")
    
    # Preprocess
    X_train, X_test, y_train, y_test, scaler, encoders = preprocess_data(
        df, target_column=target_column
    )
    
    # Train models
    results, trained_models = train_models(X_train, X_test, y_train, y_test)
    
    # Select best model
    best_model_name, best_model = select_best_model(results, trained_models)
    
    # Save model
    model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'fraud_model.pkl')
    save_model(best_model, scaler, encoders, model_path)
    
    return best_model, scaler, encoders, results, best_model_name


if __name__ == "__main__":
    main()
