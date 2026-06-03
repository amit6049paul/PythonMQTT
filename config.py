# config.py — MQTT Broker Configuration

# ── Topic (shared across all brokers) ────────────────
TOPIC = "home/sensors/temperature"   # Change to your topic

# ── Message Options (shared across all brokers) ───────
QOS    = 1     # 0 = at most once | 1 = at least once | 2 = exactly once
RETAIN = False # True = broker keeps last msg for new subscribers

# ── Broker Definitions ───────────────────────────────
# Each entry: (label, host, port, client_id)
BROKERS = [
    {
        "label":     "HiveMQ",
        "host":      "broker.hivemq.com",
        "port":      1883,
        "client_id": "hivemq-python-publisher",
        # "username": "",   # uncomment if auth is needed
        # "password": "",
        # "tls": False,     # set True + port=8883 for TLS
    },
    {
        "label":     "EMQX",
        "host":      "broker.emqx.io",
        "port":      1883,
        "client_id": "emqx-python-publisher",
        # "username": "",
        # "password": "",
        # "tls": False,
    },
]
