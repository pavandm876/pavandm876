# Smart Agriculture Monitoring System

A learning project that collects soil and environmental sensor readings and displays them on a local Flask dashboard.

## Features
- Flask API accepts sensor readings as JSON.
- Dashboard refreshes automatically every five seconds.
- Input validation for soil moisture, temperature, humidity, and rain status.
- Starter structure for later hardware integration.

> Status: starter software implementation. Hardware wiring, sensor calibration, and end-to-end hardware testing are still required.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

## Test the API
```bash
curl -X POST http://127.0.0.1:5000/api/readings -H "Content-Type: application/json" -d "{\"soil_moisture\":42,\"temperature_c\":27.5,\"humidity_percent\":61,\"rain_detected\":false}"
```

## API
- POST /api/readings — submit a JSON sensor reading.
- GET /api/readings/latest — retrieve the latest reading.

This prototype does not control irrigation. Calibrate sensors before interpreting measurements. Add authentication and HTTPS before exposing it beyond a trusted local network.
