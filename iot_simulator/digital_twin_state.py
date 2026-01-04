import random

def compute_state(app, hour, occupancy):
    if app["duty_cycle"] == "24x7":
        return "ON"

    if app["duty_cycle"] == "evening" and 18 <= hour <= 23:
        return "ON"

    if app["duty_cycle"] == "workhours" and 10 <= hour <= 17:
        return "ON"

    if app["duty_cycle"] == "occasional":
        return "ON" if random.random() > 0.7 else "OFF"

    if occupancy == "away":
        return "OFF"

    return "OFF"
