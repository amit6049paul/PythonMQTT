"""
MQTT Publisher — Multi-Broker
Publishes the same messages to multiple MQTT brokers concurrently
using threading (one thread per broker).
"""

import paho.mqtt.client as mqtt
import json
import time
import random
import threading
from datetime import datetime
from config import BROKERS, TOPIC, QOS, RETAIN


# ── Helpers ──────────────────────────────────────────────────────────────────

def build_payload(index: int) -> str:
    """Build a JSON payload with simulated sensor data."""
    payload = {
        "message_id": index,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "sensor": "temperature",
        "value": round(random.uniform(20.0, 35.0), 2),
        "unit": "celsius",
    }
    return json.dumps(payload)


def make_callbacks(label: str):
    """Return on_connect / on_publish callbacks tagged with the broker label."""

    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print(f"  ✅ [{label}] Connected")
        else:
            print(f"  ❌ [{label}] Connection failed (rc={rc})")

    def on_publish(client, userdata, mid):
        print(f"  ↳  [{label}] Message ID {mid} acknowledged by broker")

    return on_connect, on_publish


# ── Per-broker publish task ───────────────────────────────────────────────────

def publish_to_broker(broker: dict, payloads: list, results: dict):
    """
    Connect to a single broker and publish all pre-built payloads.
    Results (success/failure counts) are written into the shared `results` dict.
    """
    label = broker["label"]
    host  = broker["host"]
    port  = broker["port"]
    cid   = broker["client_id"]

    on_connect, on_publish = make_callbacks(label)

    client = mqtt.Client(client_id=cid)
    client.on_connect = on_connect
    client.on_publish = on_publish

    if broker.get("username"):
        client.username_pw_set(broker["username"], broker.get("password", ""))
    if broker.get("tls"):
        client.tls_set()

    success = 0
    try:
        client.connect(host, port, keepalive=60)
        client.loop_start()
        time.sleep(0.5)  # wait for connection handshake

        for i, payload in enumerate(payloads, start=1):
            result = client.publish(TOPIC, payload, qos=QOS, retain=RETAIN)
            result.wait_for_publish()
            print(f"  📤 [{label}] ({i}/{len(payloads)}) → '{TOPIC}' : {payload}")
            success += 1

    except Exception as exc:
        print(f"  ⚠️  [{label}] Error: {exc}")
    finally:
        client.loop_stop()
        client.disconnect()
        print(f"  🔌 [{label}] Disconnected\n")

    results[label] = {"success": success, "total": len(payloads)}


# ── Main entry point ──────────────────────────────────────────────────────────

def publish_messages(count: int = 5, interval: float = 1.0):
    """
    Build payloads once, then publish them to every configured broker
    concurrently (one thread per broker).
    """
    # Build payloads upfront so every broker gets identical messages
    payloads = [build_payload(i) for i in range(1, count + 1)]

    print(f"🚀 Publishing {count} message(s) to {len(BROKERS)} broker(s) on topic '{TOPIC}'\n")
    print("─" * 60)

    results  = {}
    threads  = []

    for broker in BROKERS:
        t = threading.Thread(
            target=publish_to_broker,
            args=(broker, payloads, results),
            name=broker["label"],
            daemon=True,
        )
        threads.append(t)

    # Start all threads (connections happen in parallel)
    for t in threads:
        t.start()

    # Honour the interval between messages — threads publish independently
    # but we stagger wakeups so output is more readable
    time.sleep(count * interval + 2)  # generous wait for all threads to finish

    for t in threads:
        t.join(timeout=30)

    # ── Summary ──────────────────────────────────────────────────────────────
    print("─" * 60)
    print("📊 Summary")
    for label, r in results.items():
        status = "✅" if r["success"] == r["total"] else "⚠️ "
        print(f"   {status} {label}: {r['success']}/{r['total']} messages published")
    print()


if __name__ == "__main__":
    publish_messages(count=5, interval=1.0)
