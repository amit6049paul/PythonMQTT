# 🛰️ MQTT Publisher — Multi-Broker Python Project

A Python project that publishes JSON messages to **multiple MQTT brokers concurrently** using `paho-mqtt` and Python threading.

Currently configured brokers:
| # | Broker  | Host                 | Port |
|---|---------|----------------------|------|
| 1 | HiveMQ  | `broker.hivemq.com`  | 1883 |
| 2 | EMQX    | `broker.emqx.io`     | 1883 |

---

## 📁 Project Structure

```
mqtt_project/
├── config.py        # All broker definitions + shared topic/QoS settings
├── publisher.py     # Publishes to ALL brokers concurrently (threaded)
├── subscriber.py    # Test subscriber — listens on one or all brokers
└── requirements.txt
```

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Start the subscriber first — Terminal A
```bash
# Listen on all configured brokers
python subscriber.py

# Or listen on just one broker by label
python subscriber.py HiveMQ
python subscriber.py EMQX
```

### 3. Run the publisher — Terminal B
```bash
python publisher.py
```

### Expected publisher output
```
🚀 Publishing 5 message(s) to 2 broker(s) on topic 'home/sensors/temperature'

────────────────────────────────────────────────────────────
  ✅ [HiveMQ] Connected
  ✅ [EMQX] Connected
  📤 [HiveMQ] (1/5) → 'home/sensors/temperature' : {"message_id": 1, ...}
  📤 [EMQX]   (1/5) → 'home/sensors/temperature' : {"message_id": 1, ...}
  ↳  [HiveMQ] Message ID 1 acknowledged by broker
  ↳  [EMQX]   Message ID 1 acknowledged by broker
  ...
  🔌 [HiveMQ] Disconnected
  🔌 [EMQX]   Disconnected

────────────────────────────────────────────────────────────
📊 Summary
   ✅ HiveMQ : 5/5 messages published
   ✅ EMQX   : 5/5 messages published
```

---

## ⚙️ Configuration (`config.py`)

### Shared settings
| Setting  | Default                      | Description                                           |
|----------|------------------------------|-------------------------------------------------------|
| `TOPIC`  | `home/sensors/temperature`   | MQTT topic to publish/subscribe                       |
| `QOS`    | `1`                          | 0 = at most once · 1 = at least once · 2 = exactly once |
| `RETAIN` | `False`                      | Broker retains last message for new subscribers       |

### Adding or removing a broker

Edit the `BROKERS` list in `config.py`:

```python
BROKERS = [
    {
        "label":     "HiveMQ",
        "host":      "broker.hivemq.com",
        "port":      1883,
        "client_id": "hivemq-python-publisher",
    },
    {
        "label":     "EMQX",
        "host":      "broker.emqx.io",
        "port":      1883,
        "client_id": "emqx-python-publisher",
    },
    # Add more brokers here — publisher & subscriber pick them up automatically
]
```

Each entry supports these optional keys:

| Key        | Type   | Default | Description                        |
|------------|--------|---------|------------------------------------|
| `username` | `str`  | —       | Username for authenticated brokers |
| `password` | `str`  | —       | Password for authenticated brokers |
| `tls`      | `bool` | `False` | Enable TLS/SSL (use port `8883`)   |

---

## 🔐 Authentication / TLS

Uncomment and fill in the optional fields per broker in `config.py`:

```python
{
    "label":     "MySecureBroker",
    "host":      "mqtt.example.com",
    "port":      8883,
    "client_id": "secure-publisher",
    "username":  "alice",
    "password":  "s3cr3t",
    "tls":       True,
}
```

---

## 💡 Customise the Payload

Edit `build_payload()` in `publisher.py`:

```python
payload = {
    "device":      "esp32-01",
    "temperature": 28.5,
    "humidity":    60,
}
```

---

## 🌐 Free Public Brokers for Testing

| Broker            | Host                  | Port |
|-------------------|-----------------------|------|
| HiveMQ Public     | `broker.hivemq.com`   | 1883 |
| EMQX Public       | `broker.emqx.io`      | 1883 |
| Eclipse Mosquitto | `test.mosquitto.org`  | 1883 |
