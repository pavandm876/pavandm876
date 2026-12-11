from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

latest_reading = {
    "soil_moisture": None,
    "temperature_c": None,
    "humidity_percent": None,
    "rain_detected": None,
    "received_at": None,
}


def valid_number(value, minimum, maximum):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and minimum <= value <= maximum
    )


@app.get("/")
def dashboard():
    return render_template("index.html")


@app.get("/api/readings/latest")
def get_latest_reading():
    return jsonify(latest_reading)


@app.post("/api/readings")
def receive_reading():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Expected a JSON object"}), 400

    soil = payload.get("soil_moisture")
    temperature = payload.get("temperature_c")
    humidity = payload.get("humidity_percent")
    rain = payload.get("rain_detected")

    if not valid_number(soil, 0, 100):
        return jsonify({"error": "soil_moisture must be between 0 and 100"}), 400
    if not valid_number(temperature, -40, 80):
        return jsonify({"error": "temperature_c is outside the accepted range"}), 400
    if not valid_number(humidity, 0, 100):
        return jsonify({"error": "humidity_percent must be between 0 and 100"}), 400
    if not isinstance(rain, bool):
        return jsonify({"error": "rain_detected must be true or false"}), 400

    latest_reading.update({
        "soil_moisture": round(float(soil), 1),
        "temperature_c": round(float(temperature), 1),
        "humidity_percent": round(float(humidity), 1),
        "rain_detected": rain,
        "received_at": datetime.now(timezone.utc).isoformat(),
    })
    return jsonify({"status": "accepted", "reading": latest_reading}), 201


if __name__ == "__main__":
    # Local-network access is useful for a sensor node. Do not expose publicly
    # without authentication, HTTPS, and deployment hardening.
    app.run(host="0.0.0.0", port=5000, debug=False)
