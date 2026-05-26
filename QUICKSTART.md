#!/bin/bash
# Quick Start Guide for Fraud Detection Analytics System
# This script provides convenient commands to run all components

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║   FRAUD DETECTION ANALYTICS - QUICK START GUIDE               ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Display available commands
echo "📋 AVAILABLE COMMANDS:"
echo ""
echo "1. INSTALL DEPENDENCIES:"
echo "   pip install -r requirements.txt"
echo ""

echo "2. START API SERVER (Port 8000):"
echo "   python api/main.py"
echo ""
echo "   After starting, visit:"
echo "   - API: http://localhost:8000"
echo "   - API Docs: http://localhost:8000/docs"
echo "   - ReDoc: http://localhost:8000/redoc"
echo ""

echo "3. START STREAMLIT DASHBOARD (Port 8501):"
echo "   streamlit run dashboard/app.py"
echo ""
echo "   After starting, visit:"
echo "   - Dashboard: http://localhost:8501"
echo ""

echo "4. RUN TRANSACTION SIMULATOR:"
echo ""
echo "   a) Send 50 transactions (default):"
echo "      python simulator/transaction_generator.py --transactions 50"
echo ""
echo "   b) Send 100 transactions with custom delay:"
echo "      python simulator/transaction_generator.py --transactions 100 --delay 1"
echo ""
echo "   c) Batch predict from CSV:"
echo "      python simulator/transaction_generator.py --batch-csv data/credit_card_fraud_10k.csv"
echo ""

echo "5. JUPYTER NOTEBOOK (Data Analysis):"
echo "   jupyter notebook notebooks/eda.ipynb"
echo ""

echo "6. TRAIN NEW MODEL:"
echo "   cd src"
echo "   python train.py"
echo ""

echo "─────────────────────────────────────────────────────────────────"
echo ""
echo "🚀 RECOMMENDED WORKFLOW (3 Terminals):"
echo ""
echo "Terminal 1:"
echo "  python api/main.py"
echo ""
echo "Terminal 2:"
echo "  streamlit run dashboard/app.py"
echo ""
echo "Terminal 3:"
echo "  python simulator/transaction_generator.py --transactions 50"
echo ""
echo "Then open:"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Dashboard: http://localhost:8501"
echo ""
echo "─────────────────────────────────────────────────────────────────"
echo ""
echo "📊 API TESTING WITH CURL:"
echo ""
echo "Health Check:"
echo '  curl http://localhost:8000/health'
echo ""
echo "Single Prediction:"
echo '  curl -X POST http://localhost:8000/predict \'
echo '    -H "Content-Type: application/json" \'
echo '    -d "{"
echo '      \"amount\": 150.0,'
echo '      \"transaction_hour\": 14,'
echo '      \"merchant_category\": \"Electronics\",'
echo '      \"foreign_transaction\": 0,'
echo '      \"location_mismatch\": 0,'
echo '      \"device_trust_score\": 75,'
echo '      \"velocity_last_24h\": 2,'
echo '      \"cardholder_age\": 35'
echo '    }"'
echo ""
echo "─────────────────────────────────────────────────────────────────"
echo ""
echo "📈 MODEL PERFORMANCE:"
echo ""
echo "  Model: Gradient Boosting"
echo "  Accuracy: 99.90%"
echo "  Precision: 100%"
echo "  Recall: 93.33%"
echo "  F1-Score: 0.9655"
echo ""
echo "─────────────────────────────────────────────────────────────────"
echo ""
echo "For more information, see README.md"
echo ""
