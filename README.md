# 🛰️ What's Above Me?

> A real-time satellite tracking application with a full web interface, interactive maps, live charts, search history, and Docker support — powered by orbital mechanics and live US Space Force data.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey?style=flat-square&logo=flask)
![Skyfield](https://img.shields.io/badge/Skyfield-1.49-green?style=flat-square)
![Space--Track](https://img.shields.io/badge/Data-Space--Track.org-orange?style=flat-square)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

---

## 📸 Demo

```
╔══════════════════════════════════════════════════════════════╗
║  🛰️  What's Above Me?                  TRACKER    HISTORY   ║
╠══════════════════════════════════════════════════════════════╣
║  🕐 UTC: 2026-06-21 11:13:24 UTC   🌍 Local: 13:13 CEST    ║
╠══════════════════════════════════════════════════════════════╣
║     10 TRACKED      │    2 VISIBLE    │    10 PASSES 24H    ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║              🗺️  Interactive Satellite Map                   ║
║         [Folium — click markers for satellite info]          ║
║                                                              ║
╠══════════════════════════════════════════════════════════════╣
║   📊 DISTANCES            │   🎯 SKY MAP                     ║
║   ISS (ZARYA)  ████████   │   [Polar — elevation angles]     ║
║   NOAA 19      ██████     │   🔴 visible  ⬛ below horizon   ║
║   TERRA        ████       │                                  ║
╠══════════════════════════════════════════════════════════════╣
║   🛰️  SATELLITE POSITIONS      last updated: 13:14:05        ║
║                                🔄 Next update in 24s         ║
║   ISS (ZARYA)    👁️ Visible   25.0°   240.9°    1,615 km   ║
║   NOAA 19        👁️ Horizon    5.7°   327.6°    2,865 km   ║
║   TERRA             Below   -30.2°    12.2°    7,684 km   ║
╚══════════════════════════════════════════════════════════════╝
```

---

## ✨ Features

### 🌐 Web Interface (`app.py`)
- 🗺️ **Interactive satellite map** — Folium/Leaflet map with clickable markers and search radius circle
- 📊 **Live charts** — distance bar chart and polar sky map powered by Chart.js
- ⚡ **Auto-refresh every 30 seconds** — positions, charts, and map update without page reload
- 🌍 **Local time at location** — shows exact local time based on observer coordinates
- 🏙️ **City presets** — 12 major cities available in a dropdown
- 📋 **Search history page** — every search saved to SQLite with full statistics
- 📈 **Statistics dashboard** — most searched city, most tracked satellite, best pass ever recorded

### 🖥️ CLI Interface (`main.py`)
- ⚙️ **argparse** — full command-line argument support
- 💾 **Export reports** — save results as `.json` or `.txt`
- 📊 **Matplotlib charts** — sky map + distance chart in separate windows
- 🗺️ **HTML map export** — generates and auto-opens interactive map in browser

### 🛰️ Core Tracking (`satellite_tracker.py`)
- 👁️ **Real-time visibility** — azimuth, elevation angle, distance, height above Earth
- 🔭 **Pass prediction** — AOS, TCA, LOS times for the next 24 hours
- ⭐ **Pass quality rating** — Excellent / Good / Low based on maximum elevation
- 📡 **Live TLE data** — authenticated download from Space-Track.org (US Space Force)
- 📦 **Offline fallback** — works without internet using built-in TLE data
- 📄 **Full logging** — all events recorded to `app.log`

### 🐳 DevOps
- **Dockerfile** — production-ready container image
- **docker-compose.yml** — one command deployment with persistent volumes
- **Health check** — Docker monitors app availability automatically

---

## 🛸 Tracked Satellites

| Satellite | Type | Altitude | Agency |
|---|---|---|---|
| ISS (ZARYA) | Space Station | ~400 km | NASA / Roscosmos |
| Tiangong | Space Station | ~400 km | CNSA |
| Hubble Space Telescope | Observatory | ~540 km | NASA |
| NOAA 19 | Weather | ~870 km | NOAA |
| Terra | Earth Observation | ~710 km | NASA |
| Aqua | Earth Observation | ~710 km | NASA |
| Suomi NPP | Weather / Climate | ~830 km | NOAA / NASA |
| Meteor-M 2 | Weather | ~830 km | Roscosmos |
| Landsat 8 | Earth Observation | ~705 km | USGS / NASA |
| Sentinel-2A | Earth Observation | ~786 km | ESA |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+ **or** Docker Desktop
- Free account at [space-track.org](https://www.space-track.org/auth/createAccount)

### Configure credentials

Create a `.env` file in the project root:

```env
SPACETRACK_LOGIN=your@email.com
SPACETRACK_PASSWORD=yourpassword
```

> ⚠️ Never commit `.env` to GitHub — it's already in `.gitignore`

---

### Option A — Run with Docker (recommended)

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/whats-above-me.git
cd whats-above-me

# Build and start
docker compose up --build

# Open in browser
http://localhost:5000
```

To stop:
```bash
docker compose down
```

---

### Option B — Run with Python

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/whats-above-me.git
cd whats-above-me

# Create and activate virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start web interface
python app.py
```

---

## ▶️ Usage

### Web Interface

```bash
python app.py
# or
docker compose up
```

| Page | URL | Description |
|---|---|---|
| Tracker | `http://localhost:5000` | Search form with city presets |
| Results | `http://localhost:5000/track` | Map, charts, positions, passes |
| History | `http://localhost:5000/history` | Past searches + statistics |
| API | `http://localhost:5000/api/positions` | JSON endpoint for live updates |

---

### CLI Interface

```bash
# Interactive mode — enter coordinates manually
python main.py

# Use a preset city
python main.py --city Warsaw
python main.py --city Tokyo

# Use custom coordinates
python main.py --lat 52.2297 --lon 21.0122 --elev 100

# Show matplotlib charts
python main.py --city Warsaw --plot

# Open interactive map in browser
python main.py --city Warsaw --map

# Save report to file
python main.py --city Warsaw --save json
python main.py --city Warsaw --save txt
python main.py --city Warsaw --save both

# Everything at once
python main.py --city Warsaw --plot --map --save both

# List available cities
python main.py --cities
```

---

## 🌍 Available City Presets

| City | Latitude | Longitude |
|---|---|---|
| Warsaw | 52.2297°N | 21.0122°E |
| Moscow | 55.7558°N | 37.6173°E |
| London | 51.5074°N | 0.1278°W |
| New York | 40.7128°N | 74.0060°W |
| Tokyo | 35.6762°N | 139.6503°E |
| Sydney | 33.8688°S | 151.2093°E |
| Dubai | 25.2048°N | 55.2708°E |
| Singapore | 1.3521°N | 103.8198°E |
| Paris | 48.8566°N | 2.3522°E |
| Berlin | 52.5200°N | 13.4050°E |
| Kyiv | 50.4501°N | 30.5234°E |
| Toronto | 43.6532°N | 79.3832°W |

---

## 📁 Project Structure

```
whats-above-me/
│
├── 🐍 Python
│   ├── app.py                # Flask web application + REST API
│   ├── main.py               # CLI interface with argparse
│   ├── satellite_tracker.py  # Core: TLE loading, orbital calculations
│   ├── visualizer.py         # Charts: matplotlib + folium map
│   └── database.py           # SQLite: search history + statistics
│
├── 🌐 Web
│   ├── templates/
│   │   ├── base.html         # Base layout with navigation
│   │   ├── index.html        # Search form with city presets
│   │   ├── results.html      # Results: map + charts + tables + live refresh
│   │   └── history.html      # Search history + statistics dashboard
│   └── static/
│       └── style.css         # Dark red theme
│
├── 🐳 Docker
│   ├── Dockerfile            # Container image definition
│   ├── docker-compose.yml    # Multi-service orchestration
│   └── .dockerignore         # Files excluded from image
│
├── ⚙️ Config
│   ├── requirements.txt      # Python dependencies (pinned)
│   ├── .env                  # Space-Track credentials (not in git)
│   ├── .gitignore            # Git exclusions
│   └── README.md             # This file
│
└── 📊 Generated at runtime
    ├── database.db           # SQLite database
    ├── app.log               # Application log
    └── static/map.html       # Generated satellite map
```

---

## ⚙️ Configuration

**Search settings** in `main.py` and `app.py`:
```python
SEARCH_RADIUS_KM = 5000.0   # nearby satellite search radius (km)
HOURS_AHEAD      = 24        # pass prediction window (hours)
```

**Auto-refresh interval** in `templates/results.html`:
```javascript
const REFRESH_SECONDS = 30;  // live update interval (seconds)
```

---

## 🔭 How It Works

### 1. TLE Data
**Two-Line Element sets** are the standard format for encoding satellite orbits, used by NASA, ESA, and all major space agencies since the 1960s. Each satellite has a 3-line record encoding its inclination, eccentricity, mean motion, and epoch. Data is fetched from **Space-Track.org** — the official US Space Force catalog tracking 50,000+ objects.

### 2. SGP4 Propagation Model
Skyfield implements **SGP4** (Simplified General Perturbations 4) — the industry-standard algorithm for predicting satellite positions from TLE data. It models Earth's oblateness, atmospheric drag, solar radiation pressure, and third-body gravitational effects from the Moon and Sun.

### 3. Topocentric Coordinates
The observer's **WGS84** geodetic position is converted to an ECI (Earth-Centered Inertial) vector. Subtracting this from the satellite's ECI position gives the topocentric difference vector, which is then converted to:
- **Azimuth** — compass bearing (0° = North, clockwise)
- **Elevation** — angle above the horizon (> 0° = currently visible)
- **Range** — straight-line distance to the satellite

### 4. Pass Prediction
Skyfield's `find_events()` numerically scans a future time window for zero-crossings of the elevation function:
```
AOS — Acquisition of Signal    (elevation crosses 0° upward)
TCA — Time of Closest Approach (elevation reaches maximum)
LOS — Loss of Signal           (elevation crosses 0° downward)
```

### 5. Live Web Updates
A JavaScript `fetch()` loop calls the `/api/positions` Flask endpoint every 30 seconds. The server recalculates positions, regenerates the Folium map, and returns JSON. The browser updates the DOM, charts, and reloads the map iframe — all without a page reload.

---

## 📦 Dependencies

| Library | Version | Purpose |
|---|---|---|
| [skyfield](https://rhodesmill.org/skyfield/) | 1.49 | SGP4 orbital mechanics engine |
| [flask](https://flask.palletsprojects.com/) | 3.0.0 | Web framework + REST API |
| [requests](https://docs.python-requests.org/) | 2.31.0 | Space-Track API authentication |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | 1.0.0 | Credentials from .env file |
| [timezonefinder](https://pypi.org/project/timezonefinder/) | 6.5.0 | Timezone lookup from coordinates |
| [pytz](https://pypi.org/project/pytz/) | 2024.1 | Timezone-aware datetime handling |
| [matplotlib](https://matplotlib.org/) | 3.9.0 | CLI sky map + distance charts |
| [folium](https://python-visualization.github.io/folium/) | 0.17.0 | Interactive Leaflet.js maps |
| [gunicorn](https://gunicorn.org/) | 21.2.0 | Production WSGI server |

*Frontend: [Chart.js 4.4](https://www.chartjs.org/) loaded from CDN*
*Database: SQLite — built into Python standard library*

---

## 🗺️ Roadmap

- [ ] More satellites — expand beyond 10 tracked objects
- [ ] Browser push notifications — alert when ISS is about to pass overhead
- [ ] Export to KML — view orbital paths in Google Earth
- [ ] Dark/Light theme toggle
- [ ] Deploy to cloud — Railway, Render, or Fly.io

---

## 📄 License

This project is licensed under the MIT License.

---

## 👤 Author

**Pavlo Budko**

Portfolio project exploring satellite tracking, orbital mechanics, and full-stack Python development — from raw TLE data and SGP4 mathematics to a live web application with Docker deployment.

---

*Live TLE data: [Space-Track.org](https://www.space-track.org) — 18th Space Defense Squadron, US Space Force*

*Orbital mechanics: [Skyfield](https://rhodesmill.org/skyfield/) by Brandon Rhodes*

*Maps: [Folium](https://python-visualization.github.io/folium/) + [OpenStreetMap](https://www.openstreetmap.org/) contributors © CARTO*