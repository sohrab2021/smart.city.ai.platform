import json
import logging
import os
import httpx
import paho.mqtt.client as mqtt

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
log = logging.getLogger("smartcity.mqtt")
api_url = os.getenv("API_URL", "http://api:8000").rstrip("/")
token = os.getenv("INGEST_API_TOKEN", "")
topic_prefix = os.getenv("MQTT_TOPIC_PREFIX", "smartcity").strip("/")
username = os.getenv("MQTT_USERNAME", "")
password = os.getenv("MQTT_PASSWORD", "")
if not username or not password or not token:
    raise SystemExit("MQTT_USERNAME, MQTT_PASSWORD and INGEST_API_TOKEN must be configured")

# یک کلاینت HTTP مشترک تا اتصال‌ها بین پیام‌های MQTT بازاستفاده شوند.
http_client = httpx.Client(timeout=8.0)

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        topic = f"{topic_prefix}/telemetry/+"
        client.subscribe(topic, qos=1)
        log.info("MQTT connected; subscribed to %s", topic)
    else:
        log.error("MQTT connection failed with reason code %s", reason_code)

def on_message(client, userdata, message):
    sensor_code = message.topic.rsplit("/", 1)[-1]
    try:
        payload = json.loads(message.payload.decode("utf-8"))
        if not isinstance(payload, dict):
            log.warning("Invalid MQTT payload on %s: expected a JSON object", message.topic)
            return
        payload["sensor_code"] = sensor_code
        payload.setdefault("source", "mqtt")
        response = http_client.post(f"{api_url}/api/v1/telemetry", json=payload, headers={"X-Ingest-Token": token})
        if response.status_code not in (200, 201):
            log.warning("Telemetry rejected for sensor %s: HTTP %s", sensor_code, response.status_code)
        else:
            log.info("Telemetry accepted for sensor %s", sensor_code)
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, ValueError) as exc:
        log.warning("Invalid MQTT payload on %s: %s", message.topic, exc)
    except httpx.HTTPError as exc:
        log.error("API request failed for sensor %s: %s", sensor_code, exc)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="smartcity-telemetry-ingestor")
client.username_pw_set(username, password)
client.on_connect = on_connect
client.on_message = on_message
client.connect(os.getenv("MQTT_HOST", "mqtt"), int(os.getenv("MQTT_PORT", "1883")), keepalive=45)
client.loop_forever()
