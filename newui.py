import streamlit as st
import pandas as pd
import joblib
import os 
st.set_page_config(layout="wide")

def load_model_or_mock(model_path, model_name):
    try:
        pipeline = joblib.load(model_path)
        return pipeline, False 
    except FileNotFoundError:
        st.error(f"🚨 Error: '{model_path}' not found. Using a **Mock Model** for demonstration.")
        class MockPipeline:
            def predict(self, data):
                is_transfer = data['type'][0] == 'TRANSFER'
                is_high_amount = data['amount'][0] > 50000
                has_sufficient_balance = data['oldbalanceOrg'][0] > data['amount'][0] if 'oldbalanceOrg' in data.columns else True

                if is_transfer and is_high_amount and has_sufficient_balance:
                    return [1]
                return [0]

            def predict_proba(self, data):
                pred = self.predict(data)[0]
                if pred == 1:
                    return [[0.2, 0.8]]
                return [[0.95, 0.05]]
        return MockPipeline(), True 


st.markdown("""
<style>
/* Header Styling */
.st-emotion-cache-18ni3sq { /* Streamlit container for the whole app */
    background-color: #f7f9fc; /* Light background color */
}
.st-emotion-cache-10ohe8c { /* Main header container */
    padding-top: 0rem;
    padding-bottom: 0rem;
}
.stApp header {
    visibility: hidden;
}

/* Custom Card Styling for Inputs */
.input-card {
    background-color: #ffffff;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    margin-bottom: 15px;
}

/* Prediction Button Styling */
div.stButton > button:first-child {
    background-color: #4CAF50; /* Green color */
    color: white;
    font-weight: bold;
    font-size: 18px;
    padding: 10px 24px;
    border-radius: 8px;
    border: none;
    box-shadow: 0 4px #999;
    transition-duration: 0.4s;
    width: 100%; /* Make it full width */
}
div.stButton > button:first-child:hover {
    background-color: #45a049;
    box-shadow: 0 2px #666;
    transform: translateY(2px);
}

/* Result Box Styling */
.stSuccess > div {
    background-color: #e6ffed;
    border-left: 5px solid #4CAF50;
}
.stError > div {
    background-color: #ffe6e6;
    border-left: 5px solid #f44336;
}
</style>
""", unsafe_allow_html=True)

st.title("AI-Powered Financial Fraud Detector")
st.markdown("---")
st.subheader("Configuration & Input Details")

selected_model_name = st.selectbox(
    "Select ML Model for Prediction",
    ["Logistic Regression", "Random Forest"],
    help="Choose the underlying machine learning model for fraud assessment."
)

if selected_model_name == "Logistic Regression":
    MODEL_PATH = "fraud_detection_pipeline.pkl"
else: # Random Forest
    MODEL_PATH = "fraud_detection_random_forest_pipeline.pkl"

pipeline, is_mock = load_model_or_mock(MODEL_PATH, selected_model_name)

st.info("Enter the six key parameters of the transaction below. The selected model will assess the risk.")

with st.container():

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Transaction Parameters")
        transaction_type = st.selectbox(
            "Transaction Type",
            ["PAYMENT", "TRANSFER", "CASH_OUT", "DEBIT", "CASH_IN"],
            help="The type of transaction (e.g., TRANSFER, CASH_OUT)."
        )
        amount = st.number_input(
            "Amount (USD)",
            min_value=0.0,
            value=1000.00,
            step=100.0,
            format="%.2f",
            help="The monetary value of the transaction."
        )

    with col2:
        st.markdown("#### Sender & Receiver Balances")
        col2_1, col2_2 = st.columns(2)
        
        with col2_1:
            oldbalanceOrg = st.number_input("Sender: Old Balance", min_value=0.0, value=1000.0, format="%.2f")
            newbalanceOrig = st.number_input("Sender: New Balance", min_value=0.0, value=0.0, format="%.2f")
        
        with col2_2:
            oldbalanceDest = st.number_input("Receiver: Old Balance", min_value=0.0, value=0.0, format="%.2f")
            newbalanceDest = st.number_input("Receiver: New Balance", min_value=0.0, value=1000.0, format="%.2f")

    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")

if st.button("PREDICT FRAUD RISK"):
    if newbalanceOrig < 0 or newbalanceDest < 0:
        st.warning("⚠️ **Warning:** Balances should generally not be negative for a valid transaction.")
        
    # DataFrame with input values
    input_data = pd.DataFrame({
        "type": [transaction_type],
        "amount": [amount],
        "oldbalanceOrg": [oldbalanceOrg],
        "newbalanceOrig": [newbalanceOrig],
        "oldbalanceDest": [oldbalanceDest],
        "newbalanceDest": [newbalanceDest]
    })

    try:
        prediction = pipeline.predict(input_data)[0]
 
        prediction_proba = pipeline.predict_proba(input_data)[0][1] 
    except Exception as e:
        st.error(f"Prediction failed. An error occurred: {e}. Please check your model pipeline structure.")
        st.stop() 

    st.markdown("## 📊 Prediction Result")
    
    if prediction == 1:
        st.error(f"""
            ### **⚠️ FRAUDULENT TRANSACTION DETECTED!**
            **Probability of Fraud:** **{prediction_proba:.2f}**
            *Immediate action is recommended to review and potentially block this transaction.*
        """)
        
    else:
        st.success(f"""
            ### **Transaction is Legitimate.**
            **Probability of Fraud:** **{prediction_proba:.2f}**
            *The model assessed this transaction as low-risk.*
        """)
        
    st.markdown(f"***Model Used:*** **{selected_model_name}**{' (Mock Mode)' if is_mock else ''}")