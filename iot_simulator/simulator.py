import json, time, random, datetime
from kafka import KafkaProducer
from behavior_profiles import simulate_power_range
from digital_twin_state import compute_state

with open("./configs/appliances_config.json") as f:
    APPLIANCES = json.load(f)

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

def get_occupancy_state(hour):
    if 10 <= hour <= 17:
        return "away"
    if 18 <= hour <= 23:
        return "home"
    return "sleeping"

while True:
    now = datetime.datetime.utcnow()
    hour = now.hour
    occupancy = get_occupancy_state(hour)

    for app in APPLIANCES:
        state = compute_state(app, hour, occupancy)
        power = simulate_power_range(app) if state == "ON" else 0

        event = {
            "timestamp": now.isoformat(),
            "device_id": app["id"],
            "appliance_type": app["type"],
            "room": app["room"],
            "state": state,
            "occupancy": occupancy,
            "power_watts": power,
            "voltage": round(random.uniform(215, 235), 2),
            "current": round(power / 230, 2)
        }

        producer.send("iot.energy.events", value=event)
        print("Published:", event)

    time.sleep(5)
