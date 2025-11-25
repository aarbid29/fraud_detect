import streamlit as st
from kafka import KafkaConsumer
import json
import time
import pandas as pd

st.set_page_config(page_title="Fraud Detection Dashboard", layout="wide")

st.title("📊 Real-Time Fraud Detection Dashboard")

consumer = KafkaConsumer(
    "fraud_results",
    bootstrap_servers=["localhost:9092"],
    auto_offset_reset="latest",
    value_deserializer=lambda x: json.loads(x.decode("utf-8")),
)

placeholder = st.empty()
data = []

for msg in consumer:
    result = msg.value
    data.append(result)

    df = pd.DataFrame(data)

    with placeholder.container():
        st.subheader("Latest Prediction")
        st.json(result)

        st.subheader("All Predictions")
        st.dataframe(df)

        fraud_count = df[df["isFraud"] == 1].shape[0]
        safe_count = df[df["isFraud"] == 0].shape[0]

        st.metric("Fraud Cases Detected", fraud_count)
        st.metric("Normal Transactions", safe_count)
