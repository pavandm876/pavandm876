# Smart Agriculture Monitoring System (Simulation)

A Python + Flask demonstration of a smart agriculture monitoring dashboard. The project simulates soil moisture, ambient temperature, air humidity, and rain detection, then displays changing readings and a recent moisture trend in a browser.

> **Important:** This is a software simulation. It does not read physical sensors, represent calibrated field measurements, or control irrigation.

## Features

- Simulated sensor readings that change every 3 seconds.
- Dashboard cards for soil moisture, temperature, humidity, and rain detection.
- Live soil-moisture trend chart using the browser Canvas API (no chart library required).
- Pause and resume controls for the simulator.
- Field insight messages based on configurable demonstration ranges.
- In-memory history of the latest 120 samples.
- CSV export of collected simulation samples.
- JSON API for readings and an optional external sensor-ingestion endpoint.

## Project structure

```text
smart-agriculture-monitoring/
├── app.py
├── requirements.txt
├── README.md
└── templates/
    └── index.html
└── static/
    └── style.css
```

## Requirements

- Python 3.9+
- pip

## Run locally

From this directory:

```bash
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and start the server:

```bash
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser. The dashboard begins generating simulated readings automatically.

## API reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/readings/latest` | Latest reading and simulation state |
| GET | `/api/readings/history` | Stored readings (up to 120) |
| POST | `/api/simulation/tick` | Generate one simulated reading |
| POST | `/api/simulation/control` | Pause or resume simulation |
| POST | `/api/readings` | Accept a validated external sensor reading |
| GET | `/api/readings/export` | Download stored readings as CSV |

### Example: control the simulator

```bash
curl -X POST http://127.0.0.1:5000/api/simulation/control \
  -H "Content-Type: application/json" \
  -d '{"running": false}'
```

### Example: submit an external reading

```bash
curl -X POST http://127.0.0.1:5000/api/readings \
  -H "Content-Type: application/json" \
  -d '{"soil_moisture":42,"temperature_c":27.5,"humidity_percent":61,"rain_detected":false}'
```

Valid ranges are 0–100% for soil moisture and humidity, and -40–80°C for temperature. The rain field must be a JSON boolean.

## How it works

1. Flask serves the dashboard and JSON endpoints.
2. The browser requests a simulation tick every three seconds.
3. Python generates bounded, slightly varying sensor values.
4. Each sample is stored in memory and returned as JSON.
5. JavaScript updates the metric cards and draws the recent moisture trend.
6. The CSV endpoint exports the current in-memory history.

## Limitations and future work

- Data is generated for demonstration; refreshing the server resets the history.
- Thresholds are illustrative and must not be treated as crop-specific agronomic advice.
- A real deployment would need sensor calibration, persistent storage, device authentication, network security, and field validation.
- Possible extensions include crop-specific thresholds, SQLite storage, downloadable reports, and integration with a real sensor node.

## Author

**Pavan DM** · Mechatronics Engineering · Robotics and Industrial Automation
