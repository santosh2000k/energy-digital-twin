import random

BASE_POWER = {
    "Refrigerator": (140, 210),
    "AirConditioner": (900, 1400),
    "WashingMachine": (450, 700),
    "Television": (90, 160),
    "Computer": (120, 300),
    "Lighting": (20, 80)
}

def simulate_power_range(app):
    low, high = BASE_POWER.get(app["type"], (50, 120))
    return round(random.uniform(low, high), 2)
