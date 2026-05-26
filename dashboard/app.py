"""
Streamlit dashboard for fraud detection analytics.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import requests
import json
import os
import sys
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from predict import load_predictor

st.set_page_config(
    page_title="Fraud Detection Dashboard",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .fraud-high {
        background-color: #ffcccc;
    }
    .fraud-low {
        background-color: #ccffcc;
    }
</style>
""", unsafe_allow_html=True)

# Title and description
st.title("🚨 Fraud Detection Analytics Dashboard")
st.markdown("Real-time fraud detection and monitoring system for credit card transactions")

# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.radio("Select View", [
    "Dashboard",
    "Single Prediction",
    "Batch Prediction",
    "Data Analysis"
])

# Load predictor
@st.cache_resource
def load_model():
    """Load the trained model."""
    try:
        model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'fraud_model.pkl')
        return load_predictor(model_path)
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None


predictor = load_model()

if predictor is None:
    st.error("Model not loaded. Please train the model first.")
    st.stop()

# Load dataset for analysis
@st.cache_data
def load_data():
    """Load the dataset."""
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'credit_card_fraud_10k.csv')
    return pd.read_csv(csv_path)


df = load_data()


if page == "Dashboard":
    st.header("📊 Dashboard Overview")
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    total_transactions = len(df)
    fraud_cases = df['is_fraud'].sum()
    fraud_percentage = (fraud_cases / total_transactions) * 100
    avg_fraud_amount = df[df['is_fraud'] == 1]['amount'].mean()
    
    with col1:
        st.metric(
            "Total Transactions",
            f"{total_transactions:,}",
            "All records"
        )
    
    with col2:
        st.metric(
            "Fraud Cases",
            f"{fraud_cases:,}",
            f"{fraud_percentage:.2f}%"
        )
    
    with col3:
        st.metric(
            "Fraud Probability",
            f"{fraud_percentage:.2f}%",
            "of transactions"
        )
    
    with col4:
        st.metric(
            "Avg Fraud Amount",
            f"${avg_fraud_amount:.2f}",
            "when fraudulent"
        )
    
    st.divider()
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Fraud distribution
        fraud_dist = df['is_fraud'].value_counts()
        fig_fraud = px.pie(
            values=fraud_dist.values,
            names=['Non-Fraud', 'Fraud'],
            title="Fraud Distribution",
            color_discrete_map={'0': '#00cc96', '1': '#ef553b'}
        )
        st.plotly_chart(fig_fraud, use_container_width=True)
    
    with col2:
        # Transaction amount distribution
        fig_amount = px.histogram(
            df,
            x='amount',
            nbins=50,
            title="Transaction Amount Distribution",
            labels={'amount': 'Amount ($)', 'count': 'Frequency'},
            color_discrete_sequence=['#636EFA']
        )
        st.plotly_chart(fig_amount, use_container_width=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Fraud by merchant category
        fraud_by_cat = df.groupby('merchant_category')['is_fraud'].agg(['sum', 'count'])
        fraud_by_cat['percentage'] = (fraud_by_cat['sum'] / fraud_by_cat['count']) * 100
        
        fig_cat = px.bar(
            fraud_by_cat.reset_index(),
            x='merchant_category',
            y='percentage',
            title="Fraud Rate by Merchant Category",
            labels={'percentage': 'Fraud Rate (%)', 'merchant_category': 'Category'},
            color_discrete_sequence=['#FFA15A']
        )
        st.plotly_chart(fig_cat, use_container_width=True)
    
    with col2:
        # Fraud by hour
        fraud_by_hour = df.groupby('transaction_hour')['is_fraud'].agg(['sum', 'count'])
        fraud_by_hour['percentage'] = (fraud_by_hour['sum'] / fraud_by_hour['count']) * 100
        
        fig_hour = px.line(
            fraud_by_hour.reset_index(),
            x='transaction_hour',
            y='percentage',
            title="Fraud Rate by Hour of Day",
            labels={'percentage': 'Fraud Rate (%)', 'transaction_hour': 'Hour'},
            markers=True,
            color_discrete_sequence=['#FF6692']
        )
        st.plotly_chart(fig_hour, use_container_width=True)


elif page == "Single Prediction":
    st.header("🔍 Single Transaction Prediction")
    
    st.write("Enter transaction details to predict fraud probability:")
    
    col1, col2 = st.columns(2)
    
    with col1:
        amount = st.number_input("Transaction Amount ($)", min_value=0.0, value=100.0, step=0.01)
        transaction_hour = st.slider("Transaction Hour", 0, 23, 12)
        merchant_category = st.selectbox(
            "Merchant Category",
            df['merchant_category'].unique()
        )
        foreign_transaction = st.checkbox("Foreign Transaction")
        location_mismatch = st.checkbox("Location Mismatch")
    
    with col2:
        device_trust_score = st.slider("Device Trust Score", 0, 100, 75)
        velocity_last_24h = st.number_input("Transactions Last 24h", min_value=0, value=2, step=1)
        cardholder_age = st.number_input("Cardholder Age", min_value=18, max_value=100, value=35)
    
    if st.button("🔮 Predict Fraud", type="primary"):
        transaction_data = {
            'amount': amount,
            'transaction_hour': transaction_hour,
            'merchant_category': merchant_category,
            'foreign_transaction': 1 if foreign_transaction else 0,
            'location_mismatch': 1 if location_mismatch else 0,
            'device_trust_score': device_trust_score,
            'velocity_last_24h': velocity_last_24h,
            'cardholder_age': cardholder_age
        }
        
        try:
            result = predictor.predict(transaction_data)
            
            # Display results
            st.divider()
            st.subheader("Prediction Results")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Fraud Detected", "Yes" if result['is_fraud'] == 1 else "No")
            
            with col2:
                st.metric("Fraud Probability", f"{result['fraud_probability']*100:.2f}%")
            
            with col3:
                st.metric("Risk Level", result['risk_level'])
            
            with col4:
                st.metric("Non-Fraud Probability", f"{result['non_fraud_probability']*100:.2f}%")
            
            # Risk gauge
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=result['fraud_probability'] * 100,
                title="Fraud Risk",
                delta={'reference': 50},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 30], 'color': "lightgreen"},
                        {'range': [30, 70], 'color': "lightyellow"},
                        {'range': [70, 100], 'color': "lightpink"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 75
                    }
                }
            ))
            fig_gauge.update_layout(height=400)
            st.plotly_chart(fig_gauge, use_container_width=True)
            
        except Exception as e:
            st.error(f"Prediction error: {e}")


elif page == "Batch Prediction":
    st.header("📤 Batch Prediction")
    st.write("Upload a CSV file to make predictions for multiple transactions")
    
    uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
    
    if uploaded_file is not None:
        try:
            batch_df = pd.read_csv(uploaded_file)
            st.success(f"Loaded {len(batch_df)} transactions")
            
            if st.button("🔮 Predict All Transactions", type="primary"):
                # Make predictions
                results = predictor.predict_batch(batch_df.to_dict('records'))
                
                # Display results
                st.subheader("Prediction Results")
                st.dataframe(results, use_container_width=True)
                
                # Download results
                csv = results.to_csv(index=False)
                st.download_button(
                    label="📥 Download Predictions",
                    data=csv,
                    file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
                
                # Statistics
                st.divider()
                st.subheader("Batch Statistics")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("High Risk", (results['risk_level'] == 'High').sum())
                with col2:
                    st.metric("Medium Risk", (results['risk_level'] == 'Medium').sum())
                with col3:
                    st.metric("Low Risk", (results['risk_level'] == 'Low').sum())
                
        except Exception as e:
            st.error(f"Error processing file: {e}")


elif page == "Data Analysis":
    st.header("📈 Data Analysis")
    
    # Dataset overview
    st.subheader("Dataset Overview")
    st.write(f"Shape: {df.shape[0]} transactions × {df.shape[1]} features")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Missing Values", df.isnull().sum().sum())
    with col2:
        st.metric("Duplicate Rows", df.duplicated().sum())
    with col3:
        st.metric("Date Range", f"Transactions")
    
    st.divider()
    
    # Display dataset
    st.subheader("Dataset Preview")
    st.dataframe(df.head(100), use_container_width=True)
    
    st.divider()
    
    # Correlation heatmap
    st.subheader("Correlation Heatmap")
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    corr_matrix = df[numeric_cols].corr()
    
    fig_corr = px.imshow(
        corr_matrix,
        title="Feature Correlation Matrix",
        color_continuous_scale="RdBu",
        zmin=-1,
        zmax=1
    )
    st.plotly_chart(fig_corr, use_container_width=True)
    
    st.divider()
    
    # Feature statistics
    st.subheader("Feature Statistics")
    st.dataframe(df.describe(), use_container_width=True)


# Footer
st.divider()
st.markdown("""
---
**Fraud Detection Dashboard** | Built with Streamlit | Real-time ML Predictions
""")
