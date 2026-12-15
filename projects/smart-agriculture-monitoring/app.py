from collections import deque
from datetime import datetime, timezone
import csv
import io
import random
from threading import Lock

from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)
lock = Lock()
history = deque(maxlen=120)
simulation = {"running": True}
latest_reading = {
    "soil_moisture": 48.0,
    "temperature_c": 27.0,
    "humidity_percent": 62.0,
    "rain_detected": False,
    "received_at": None,
    "source": "simulation",
}
random.seed()


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def valid_number(value, minimum, maximum):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and minimum <= value <= maximum


def make_simulated_reading():
    """Generate plausible changing readings for demonstration, not real field data."""
    soil = latest_reading["soil_moisture"]
    temp = latest_reading["temperature_c"]
    humidity = latest_reading["humidity_percent"]
    rain = random.random() < 0.08
    soil_change = random.uniform(-2.0, 0.8) + (random.uniform(3.0, 7.0) if rain else 0)
    return {
        "soil_moisture": round(max(5, min(95, soil + soil_change)), 1),
        "temperature_c": round(max(16, min(42, temp + random.uniform(-0.8, 0.8))), 1),
        "humidity_percent": round(max(25, min(95, humidity + random.uniform(-2.5, 2.5) + (3 if rain else 0))), 1),
        "rain_detected": rain,
        "received_at": timestamp(),
        "source": "simulation",
    }


def record_reading(reading):
    latest_reading.update(reading)
    history.append(dict(latest_reading))


@app.get("/")
def dashboard():
    return render_template("index.html")


@app.get("/api/readings/latest")
def get_latest_reading():
    with lock:
        return jsonify({**latest_reading, "simulation_running": simulation["running"]})


@app.get("/api/readings/history")
def get_reading_history():
    with lock:
        return jsonify(list(history))


@app.post("/api/simulation/tick")
def simulation_tick():
    with lock:
        if not simulation["running"]:
            return jsonify({"status": "paused", "reading": latest_reading})
        record_reading(make_simulated_reading())
        return jsonify({"status": "generated", "reading": latest_reading}), 201


@app.post("/api/simulation/control")
def simulation_control():
    payload = request.get_json(silent=True) or {}
    running = payload.get("running")
    if not isinstance(running, bool):
        return jsonify({"error": "running must be true or false"}), 400
    with lock:
        simulation["running"] = running
    return jsonify({"simulation_running": running})


@app.post("/api/readings")
def receive_reading():
    """Optional endpoint for later hardware integration."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Expected a JSON object"}), 400
    soil, temperature = payload.get("soil_moisture"), payload.get("temperature_c")
    humidity, rain = payload.get("humidity_percent"), payload.get("rain_detected")
    if not valid_number(soil, 0, 100):
        return jsonify({"error": "soil_moisture must be between 0 and 100"}), 400
    if not valid_number(temperature, -40, 80):
        return jsonify({"error": "temperature_c must be between -40 and 80"}), 400
    if not valid_number(humidity, 0, 100):
        return jsonify({"error": "humidity_percent must be between 0 and 100"}), 400
    if not isinstance(rain, bool):
        return jsonify({"error": "rain_detected must be true or false"}), 400
    reading = {
        "soil_moisture": round(float(soil), 1),
        "temperature_c": round(float(temperature), 1),
        "humidity_percent": round(float(humidity), 1),
        "rain_detected": rain,
        "received_at": timestamp(),
        "source": "external",
    }
    with lock:
        record_reading(reading)
    return jsonify({"status": "accepted", "reading": reading}), 201


@app.get("/api/readings/export")
def export_readings():
    with lock:
        rows = list(history)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "received_at", "soil_moisture", "temperature_c",
        "humidity_percent", "rain_detected", "source"
    ])
    writer.writeheader()
    writer.writerows(rows)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=agriculture_readings.csv"},
    )


if __name__ == "__main__":
    # Local demonstration server. Do not expose publicly without hardening.
    app.run(host="127.0.0.1", port=5000, debug=False)
