"""
MQTT Subscriber — Multi-Broker (for testing)
Subscribes to the configured topic on ALL brokers simultaneously.
Run this in a separate terminal while publisher.py is running.

Usage:
    python subscriber.py              # subscribe to all brokers
    python subscriber.py HiveMQ       # subscribe to one broker by label
"""

import sys
import paho.mqtt.client as mqtt
import json
import threading
from config import BROKERS, TOPIC, QOS


def make_subscriber(broker: dict) -> mqtt.Client:
    label = broker["label"]

    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print(f"✅ [{label}] Connected — listening on '{TOPIC}'")
            client.subscribe(TOPIC, qos=QOS)
        else:
            print(f"❌ [{label}] Connection failed (rc={rc})")

    def on_message(client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
            print(f"\n📩 [{label}] Received on '{msg.topic}' | QoS {msg.qos}")
            for k, v in payload.items():
                print(f"   {k}: {v}")
        except json.JSONDecodeError:
            print(f"\n📩 [{label}] Raw: {msg.payload.decode()}")

    client = mqtt.Client(client_id=f"{broker['client_id']}-sub")
    client.on_connect = on_connect
    client.on_message = on_message

    if broker.get("username"):
        client.username_pw_set(broker["username"], broker.get("password", ""))
    if broker.get("tls"):
        client.tls_set()

    return client


def subscribe_forever(broker: dict):
    client = make_subscriber(broker)
    client.connect(broker["host"], broker["port"], keepalive=60)
    client.loop_forever()


def main():
    filter_label = sys.argv[1].strip() if len(sys.argv) > 1 else None
    targets = [b for b in BROKERS if not filter_label or b["label"] == filter_label]

    if not targets:
        print(f"❌ No broker found with label '{filter_label}'")
        print(f"   Available labels: {[b['label'] for b in BROKERS]}")
        sys.exit(1)

    print(f"🔌 Starting subscriber(s) for: {[b['label'] for b in targets]}")
    print("Press Ctrl+C to exit.\n")

    threads = [
        threading.Thread(target=subscribe_forever, args=(b,), daemon=True, name=b["label"])
        for b in targets
    ]
    for t in threads:
        t.start()

    try:
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        print("\n👋 Subscriber stopped.")


if __name__ == "__main__":
    main()
