# 🚨 Fraud Detection Analytics System

**Production-Grade Machine Learning System for Credit Card Fraud Detection**

A complete end-to-end fraud detection platform with real-time predictions, interactive dashboard, and comprehensive analytics.

---

## 📋 Table of Contents

- [Features](#-features)
- [Quick Start](#-quick-start)
- [Project Structure](#-project-structure)
- [Usage Guide](#-usage-guide)
- [API Documentation](#-api-documentation)
- [Model Performance](#-model-performance)
- [Architecture](#-architecture)
- [Troubleshooting](#-troubleshooting)

---

## ✨ Features

### 🤖 Machine Learning
- **Multiple Models**: Logistic Regression, Random Forest, Gradient Boosting
- **Model Comparison**: Automatic model selection based on F1-score
- **Best Model**: Gradient Boosting (99.90% accuracy, 93.33% recall)
- **Saved Model**: Persisted with scaler and encoders for production use

### 🔌 REST API (FastAPI)
- ✅ Health check endpoint
- ✅ Single transaction prediction
- ✅ Batch prediction support
- ✅ Input validation with Pydantic
- ✅ CORS enabled for cross-origin requests
- ✅ Interactive Swagger UI at `/docs`
- ✅ ReDoc documentation at `/redoc`

### 📊 Interactive Dashboard (Streamlit)
- **KPI Cards**: Total transactions, fraud cases, fraud percentage
- **Visualizations**: Pie charts, histograms, line charts, heatmaps
- **Single Prediction**: Real-time fraud scoring for individual transactions
- **Batch Prediction**: Upload CSV, get predictions for multiple transactions
- **Data Analysis**: Explore dataset with correlation analysis
- **Export**: Download predictions as CSV

### 🎯 Transaction Simulator
- Generate synthetic transactions with realistic patterns
- Send to API for real-time prediction testing
- Batch CSV prediction support
- Performance statistics and reporting

### 📓 Data Analysis
- Jupyter notebook with 15-part comprehensive analysis
- Dataset statistics and patterns
- Feature correlation analysis
- Fraud distribution insights
- Merchant category and temporal patterns

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation (One-time Setup)

```bash
# Navigate to project directory
cd Fraud-Detection-Analytics

# Install dependencies
pip install -r requirements.txt

# Model is pre-trained and ready to use
# (Location: models/fraud_model.pkl)
```

### Run Everything (3 Terminals)

**Terminal 1 - Start API Server:**
```bash
python api/main.py
```
- API available at `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

**Terminal 2 - Start Streamlit Dashboard:**
```bash
streamlit run dashboard/app.py
```
- Dashboard: `http://localhost:8501`

**Terminal 3 - Run Transaction Simulator:**
```bash
python simulator/transaction_generator.py --transactions 50
```

---

## 📁 Project Structure

```
Fraud-Detection-Analytics/
├── api/
│   └── main.py                    # FastAPI backend server
├── dashboard/
│   └── app.py                     # Streamlit analytics dashboard
├── data/
│   └── credit_card_fraud_10k.csv  # Dataset (10,000 transactions)
├── models/
│   └── fraud_model.pkl            # Trained Gradient Boosting model
├── notebooks/
│   └── eda.ipynb                  # Exploratory Data Analysis
├── src/
│   ├── preprocess.py              # Data preprocessing & feature engineering
│   ├── train.py                   # Model training pipeline
│   ├── evaluate.py                # Performance evaluation
│   └── predict.py                 # Prediction module
├── simulator/
│   └── transaction_generator.py   # API stress testing & simulation
├── requirements.txt               # Python dependencies
├── README.md                      # This file
└── .gitignore                     # Git ignore rules
```

---

## 📖 Usage Guide

### 🔌 API Usage

#### Health Check
```bash
curl http://localhost:8000/health
```
Response: `{"status": "healthy", "model_loaded": true}`

#### Single Transaction Prediction
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 150.0,
    "transaction_hour": 14,
    "merchant_category": "Electronics",
    "foreign_transaction": 0,
    "location_mismatch": 0,
    "device_trust_score": 75,
    "velocity_last_24h": 2,
    "cardholder_age": 35
  }'
```

Response:
```json
{
  "is_fraud": 0,
  "fraud_probability": 0.1234,
  "non_fraud_probability": 0.8766,
  "risk_level": "Low"
}
```

#### Batch Prediction
```bash
curl -X POST http://localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{
    "transactions": [
      {
        "amount": 100.0,
        "transaction_hour": 10,
        "merchant_category": "Grocery",
        "foreign_transaction": 0,
        "location_mismatch": 0,
        "device_trust_score": 85,
        "velocity_last_24h": 1,
        "cardholder_age": 40
      },
      {
        "amount": 3000.0,
        "transaction_hour": 2,
        "merchant_category": "Travel",
        "foreign_transaction": 1,
        "location_mismatch": 1,
        "device_trust_score": 10,
        "velocity_last_24h": 12,
        "cardholder_age": 55
      }
    ]
  }'
```

### 📊 Dashboard Usage

1. **Open Dashboard**: Navigate to `http://localhost:8501`
2. **View Overview**: See KPIs, fraud distribution, transaction patterns
3. **Make Prediction**: Fill form and click "🔮 Predict Fraud" button
4. **Batch Upload**: Go to "Batch Prediction" tab, upload CSV
5. **Analyze Data**: Explore correlations, distributions, statistics

### 🎯 Simulator Usage

```bash
# Send 50 transactions with 0.5s delay
python simulator/transaction_generator.py --transactions 50 --delay 0.5

# Send 100 transactions
python simulator/transaction_generator.py --transactions 100

# Batch predict from CSV
python simulator/transaction_generator.py --batch-csv data/credit_card_fraud_10k.csv

# Custom API URL
python simulator/transaction_generator.py --url http://your-server:8000 --transactions 50
```

### 📓 Data Analysis

```bash
# Start Jupyter Notebook
jupyter notebook notebooks/eda.ipynb
```

Notebook sections:
1. Import libraries
2. Load dataset
3. Data structure analysis
4. Missing values analysis
5. Target variable analysis
6. Statistical summary
7. Transaction amount analysis
8. Merchant category analysis
9. Transaction hour analysis
10. Feature flags analysis
11. Device trust score analysis
12. Velocity analysis
13. Cardholder age analysis
14. Correlation heatmap
15. Key insights & recommendations

---

## 📡 API Documentation

### Request/Response Schema

#### Transaction Input
```python
{
    "amount": float,                    # Transaction amount ($)
    "transaction_hour": int,            # 0-23
    "merchant_category": str,           # Electronics, Travel, Grocery, Food, Clothing
    "foreign_transaction": int,         # 0 or 1
    "location_mismatch": int,           # 0 or 1
    "device_trust_score": int,          # 0-100
    "velocity_last_24h": int,           # Count
    "cardholder_age": int               # Age in years
}
```

#### Prediction Response
```python
{
    "is_fraud": int,                    # 0 (non-fraud) or 1 (fraud)
    "fraud_probability": float,         # 0.0-1.0
    "non_fraud_probability": float,     # 0.0-1.0
    "risk_level": str                   # "Low", "Medium", or "High"
}
```

### Risk Level Classification
- **Low**: fraud_probability < 0.30
- **Medium**: 0.30 ≤ fraud_probability < 0.70
- **High**: fraud_probability ≥ 0.70

---

## 📊 Model Performance

### Dataset
- **Size**: 10,000 transactions
- **Fraud Rate**: 1.51% (121 frauds in training, 30 in test)
- **Class Imbalance**: Stratified split to preserve ratio

### Model Comparison (Test Set)

| Model | Accuracy | Precision | Recall | F1-Score | ⭐ Selected |
|-------|----------|-----------|--------|----------|-----------|
| Gradient Boosting | 99.90% | 100% | 93.33% | 0.9655 | ✓ |
| Random Forest | 99.70% | 100% | 80.00% | 0.8889 | |
| Logistic Regression | 99.15% | 78.26% | 60.00% | 0.6792 | |

### Confusion Matrix (Gradient Boosting)
```
              Predicted
           Non-Fraud  Fraud
Actual   Non-Fraud    1970      0
         Fraud           2     28
```

### Key Metrics
- **True Negatives**: 1970 (correctly identified non-fraud)
- **True Positives**: 28 (correctly identified fraud)
- **False Negatives**: 2 (missed fraud cases)
- **False Positives**: 0 (no false alarms)

---

## 🏗️ Architecture

### Data Flow

```
Raw Data (CSV)
    ↓
Preprocessing (Scaling, Encoding)
    ↓
Feature Engineering
    ↓
Model Training (3 models)
    ↓
Model Selection (Best F1-Score)
    ↓
Save Model + Scaler + Encoders
    ↓
FastAPI Server (Load Model)
    ↓
Predictions ←→ Streamlit Dashboard
    ↓         ←→ Transaction Simulator
    ↓         ←→ External API Clients
```

### Technology Stack

**Backend**:
- FastAPI - REST API framework
- Uvicorn - ASGI server
- Pydantic - Data validation

**ML/Data**:
- Scikit-learn - Machine learning models
- Pandas - Data manipulation
- NumPy - Numerical computing

**Frontend**:
- Streamlit - Interactive dashboard
- Plotly - Interactive visualizations
- Seaborn - Statistical visualization

**Utilities**:
- Joblib - Model serialization
- Requests - HTTP client

---

## 🔧 Configuration

### API Configuration

Edit `api/main.py`:
```python
uvicorn.run(
    app,
    host="0.0.0.0",      # Change host
    port=8000,            # Change port
    reload=False          # Set True for development
)
```

### Streamlit Configuration

Edit `dashboard/app.py` or create `.streamlit/config.toml`:
```toml
[server]
port = 8501
headless = true
```

### Risk Level Thresholds

Edit `src/predict.py`:
```python
if fraud_probability < 0.3:
    risk_level = 'Low'
elif fraud_probability < 0.7:
    risk_level = 'Medium'
else:
    risk_level = 'High'
```

---

## ❓ Troubleshooting

### API Issues

**Problem**: "Connection refused" on port 8000
```bash
# Solution: Check if API is running
netstat -ano | findstr :8000

# Kill process if stuck
taskkill /PID [PID] /F

# Restart API
python api/main.py
```

**Problem**: "Model not found"
```bash
# Solution: Train the model
cd src
python train.py
```

**Problem**: "ModuleNotFoundError"
```bash
# Solution: Ensure dependencies installed
pip install -r requirements.txt
```

### Dashboard Issues

**Problem**: "StreamlitAPIException"
```bash
# Solution: Clear Streamlit cache
streamlit cache clear

# Restart dashboard
streamlit run dashboard/app.py
```

**Problem**: Dashboard loads but shows error
```bash
# Solution: Check logs
streamlit run dashboard/app.py --logger.level=debug
```

### Simulator Issues

**Problem**: "Connection error to API"
```bash
# Solution: Ensure API is running
curl http://localhost:8000/health

# If not running, start API in another terminal
python api/main.py
```

---

## 📈 Performance Optimization

### For Production

1. **Enable Model Caching**
   - Already implemented with `@st.cache_resource`

2. **Use Uvicorn Workers**
   ```bash
   uvicorn api.main:app --workers 4 --host 0.0.0.0 --port 8000
   ```

3. **Enable Response Compression**
   ```python
   from fastapi.middleware.gzip import GZIPMiddleware
   app.add_middleware(GZIPMiddleware, minimum_size=1000)
   ```

4. **Use Connection Pooling**
   - Already optimized in Streamlit

### For Development

1. **Enable Auto-reload**
   ```bash
   uvicorn api.main:app --reload --port 8000
   ```

2. **Debug Mode**
   ```python
   # Add to api/main.py
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

---

## 📚 Dataset Features

| Feature | Type | Range | Description |
|---------|------|-------|-------------|
| transaction_id | int | - | Unique identifier |
| amount | float | $0-$3000+ | Transaction amount |
| transaction_hour | int | 0-23 | Hour of day |
| merchant_category | str | 5 categories | Type of merchant |
| foreign_transaction | int | 0/1 | International flag |
| location_mismatch | int | 0/1 | Location mismatch |
| device_trust_score | int | 0-100 | Device trustworthiness |
| velocity_last_24h | int | 0-20+ | Transactions in 24h |
| cardholder_age | int | 18-80+ | Cardholder age |
| is_fraud | int | 0/1 | Target (fraud label) |

---

## 📞 Support & Contributing

### Extending the Project

1. **Add New Models**
   - Edit `src/train.py`
   - Add model to `models` dictionary
   - Rerun training

2. **Add Features**
   - Modify `src/preprocess.py`
   - Update API schema in `api/main.py`
   - Retrain model

3. **Custom Dashboard**
   - Edit `dashboard/app.py`
   - Add new sections/pages
   - Use Streamlit components

---

## 📄 License

Open source - Available for educational and commercial use.

---

## 🎉 Getting Started

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Terminal 1: Start API
python api/main.py

# 3. Terminal 2: Start Dashboard
streamlit run dashboard/app.py

# 4. Terminal 3: Run Simulator
python simulator/transaction_generator.py --transactions 50

# 5. Open browser
# API Docs: http://localhost:8000/docs
# Dashboard: http://localhost:8501
```

---

**Built for Production ML Systems** • **Real-time Fraud Detection** • **Powered by Gradient Boosting**

Last Updated: May 2026

