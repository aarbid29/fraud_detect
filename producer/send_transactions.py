from kafka import KafkaProducer
import json
import random
import time

producer = KafkaProducer(
    bootstrap_servers=["localhost:9092"],
    value_serializer=lambda x: json.dumps(x).encode("utf-8"),
)

types = ["PAYMENT", "TRANSFER", "CASH_OUT"]

print("Producer started...")

while True:
    old_org = random.uniform(0, 200000)
    amount = round(random.uniform(10, 50000), 2)
    new_org = max(old_org - amount, 0)

    old_dest = random.uniform(0, 200000)
    new_dest = old_dest + amount

    transaction = {
        "type": random.choice(types),
        "amount": amount,
        "oldbalanceOrg": old_org,
        "newbalanceOrig": new_org,
        "oldbalanceDest": old_dest,
        "newbalanceDest": new_dest
    }
#Calls producer.send("transactions", transaction) which publishes the message to Kafka’s transactions topic.
    producer.send("transactions", transaction)
    print("Sent:", transaction)

    time.sleep(3)
 