"""
FastAPI backend for fraud detection predictions.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pydantic import BaseModel, Field
from typing import List, Optional
import os
import sys
import uvicorn

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from predict import load_predictor

# Load model once at startup
predictor = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app lifecycle - load model on startup, cleanup on shutdown."""
    global predictor
    model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'fraud_model.pkl')
    try:
        predictor = load_predictor(model_path)
        print("✓ Model loaded successfully!")
    except Exception as e:
        print(f"✗ Error loading model: {e}")
    yield
    # Cleanup on shutdown if needed
    predictor = None


# Initialize FastAPI app with lifespan
app = FastAPI(
    title="Fraud Detection API",
    description="API for detecting fraudulent credit card transactions",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Transaction(BaseModel):
    """Single transaction for prediction."""
    amount: float = Field(..., description="Transaction amount")
    transaction_hour: int = Field(..., description="Hour of transaction (0-23)")
    merchant_category: str = Field(..., description="Merchant category")
    foreign_transaction: int = Field(0, description="Is foreign transaction (0/1)")
    location_mismatch: int = Field(0, description="Location mismatch flag (0/1)")
    device_trust_score: int = Field(..., description="Device trust score (0-100)")
    velocity_last_24h: int = Field(..., description="Transactions in last 24h")
    cardholder_age: int = Field(..., description="Cardholder age")


class PredictionResponse(BaseModel):
    """Prediction response."""
    is_fraud: int
    fraud_probability: float
    non_fraud_probability: float
    risk_level: str


class BatchPredictionRequest(BaseModel):
    """Batch prediction request."""
    transactions: List[Transaction]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    model_loaded: bool


@app.get("/health", response_model=HealthResponse)
def health_check():
    """Check API and model health."""
    return {
        "status": "healthy",
        "model_loaded": predictor is not None
    }


@app.post("/predict", response_model=PredictionResponse)
def predict(transaction: Transaction):
    """
    Predict fraud for a single transaction.
    
    Args:
        transaction: Transaction details
    
    Returns:
        Fraud prediction and probability
    """
    if predictor is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        result = predictor.predict(transaction.model_dump())
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")


@app.post("/predict/batch")
def predict_batch(request: BatchPredictionRequest):
    """
    Predict fraud for multiple transactions.
    
    Args:
        request: Batch prediction request with list of transactions
    
    Returns:
        List of predictions
    """
    if predictor is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        transactions_list = [t.model_dump() for t in request.transactions]
        results = predictor.predict_batch(transactions_list)
        return results.to_dict(orient='records')
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Batch prediction error: {str(e)}")


@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "name": "Fraud Detection API",
        "version": "1.0.0",
        "description": "Credit card fraud detection system",
        "endpoints": {
            "health": "/health",
            "predict": "/predict",
            "predict_batch": "/predict/batch",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False
    )
