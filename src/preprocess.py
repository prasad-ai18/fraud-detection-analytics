"""
Data preprocessing module for fraud detection analytics.
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import os


def load_data(data_path: str) -> pd.DataFrame:
    """Load CSV data from specified path."""
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Data file not found at {data_path}")
    
    df = pd.read_csv(data_path)
    print(f"Data loaded successfully. Shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    return df


def analyze_data(df: pd.DataFrame) -> dict:
    """Analyze data structure and characteristics."""
    analysis = {
        'shape': df.shape,
        'columns': df.columns.tolist(),
        'dtypes': df.dtypes.to_dict(),
        'null_values': df.isnull().sum().to_dict(),
        'duplicates': df.duplicated().sum(),
        'missing_percentage': (df.isnull().sum() / len(df) * 100).to_dict()
    }
    
    # Find target column
    target_col = None
    possible_names = ['fraud', 'is_fraud', 'label', 'class', 'target']
    for col in possible_names:
        if col in df.columns:
            target_col = col
            break
    
    if target_col:
        analysis['target_column'] = target_col
        analysis['class_distribution'] = df[target_col].value_counts().to_dict()
        analysis['class_ratio'] = (df[target_col].sum() / len(df) * 100)
    
    return analysis


def preprocess_data(df: pd.DataFrame, target_column: str = 'is_fraud', 
                   categorical_cols: list = None) -> tuple:
    """
    Preprocess data for model training.
    
    Args:
        df: Input dataframe
        target_column: Name of target column
        categorical_cols: List of categorical column names
    
    Returns:
        X_train, X_test, y_train, y_test, scaler, encoders
    """
    
    if categorical_cols is None:
        categorical_cols = ['merchant_category']
    
    # Create a copy to avoid modifying original
    df = df.copy()
    
    # Separate features and target
    if target_column not in df.columns:
        raise ValueError(f"Target column '{target_column}' not found in dataframe")
    
    y = df[target_column]
    
    # Drop columns that shouldn't be used as features
    drop_cols = [target_column, 'transaction_id'] if 'transaction_id' in df.columns else [target_column]
    X = df.drop(columns=drop_cols)
    
    # Encode categorical variables
    encoders = {}
    for col in categorical_cols:
        if col in X.columns:
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col].astype(str))
            encoders[col] = le
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Scale numerical features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Convert back to dataframe to preserve column names
    X_train_scaled = pd.DataFrame(X_train_scaled, columns=X.columns)
    X_test_scaled = pd.DataFrame(X_test_scaled, columns=X.columns)
    
    print(f"Training set shape: {X_train_scaled.shape}")
    print(f"Test set shape: {X_test_scaled.shape}")
    print(f"Fraud cases in training: {y_train.sum()} ({y_train.sum()/len(y_train)*100:.2f}%)")
    print(f"Fraud cases in test: {y_test.sum()} ({y_test.sum()/len(y_test)*100:.2f}%)")
    
    return X_train_scaled, X_test_scaled, y_train, y_test, scaler, encoders


if __name__ == "__main__":
    # Test preprocessing
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'credit_card_fraud_10k.csv')
    df = load_data(csv_path)
    analysis = analyze_data(df)
    print("\nData Analysis:")
    for key, value in analysis.items():
        print(f"{key}: {value}")
    
    X_train, X_test, y_train, y_test, scaler, encoders = preprocess_data(df)
    print("\nPreprocessing completed successfully!")
