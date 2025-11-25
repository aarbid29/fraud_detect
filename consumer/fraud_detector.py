from kafka import KafkaConsumer, KafkaProducer
import joblib
import json
import pandas as pd
import time

# Load the full pipeline (preprocessing + model)
pipeline = joblib.load("../model/rf_model.pkl")

consumer = KafkaConsumer(
    "transactions",
    bootstrap_servers=["localhost:9092"],
    auto_offset_reset="latest",
    value_deserializer=lambda x: json.loads(x.decode("utf-8")), #turns bytes → dict.
)

producer = KafkaProducer(
    bootstrap_servers=["localhost:9092"],
    value_serializer=lambda x: json.dumps(x).encode("utf-8"),
)

print("Fraud predictor consumer started...")

for msg in consumer:
    tx = msg.value
    df = pd.DataFrame([tx])

    pred = int(pipeline.predict(df)[0])

    print(f"\nTransaction: {tx}")
    print("Fraud Prediction:", pred)

    # send to new topic for dashboard
    result = {
        "transaction": tx,
        "isFraud": pred,
        "timestamp": time.time()
    }

    producer.send("fraud_results", result)
    print("Sent result:", result)
