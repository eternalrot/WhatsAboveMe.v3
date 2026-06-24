# app.py
# Flask web interface for What's Above Me?
# Run with: python app.py
# Then open: http://localhost:5000

from flask import Flask, render_template, request, jsonify
from datetime import datetime, timezone
import json
import logging

from satellite_tracker import (
    get_satellites,
    get_city_coordinates,
    get_local_time_at_location,
    calculate_satellite_positions,
    find_nearby_satellites,
    find_next_passes_for_all,
    CITY_PRESETS,
)
from visualizer import create_satellite_map
from database import init_database, save_search, get_recent_searches, get_statistics

# ── Flask app setup ───────────────────────────────────────
app = Flask(__name__)
logger = logging.getLogger("satellite_tracker")

# Initialize database on startup
init_database()

# Load satellites once at startup — not on every request
print("🛰️  Loading satellite data...")
SATELLITES = get_satellites()
print(f"✅ Ready — {len(SATELLITES)} satellites loaded\n")


# ── Helper ────────────────────────────────────────────────

def serialize_positions(positions: list) -> str:
    """
    Converts satellite positions to a JSON string safe for JavaScript.
    Converts numpy types to plain Python types to avoid serialization errors.

    Args:
        positions: list of position dicts from calculate_satellite_positions()

    Returns:
        JSON string ready to embed in a <script> tag
    """

    return json.dumps([
        {
            "name":      p["name"],
            "altitude":  float(p["altitude"]),
            "azimuth":   float(p["azimuth"]),
            "distance":  float(p["distance"]),
            "height_km": float(p["height_km"]),
            "visible":   bool(p["altitude"] > 0),
        }
        for p in positions
    ])


# ── Routes ────────────────────────────────────────────────

@app.route("/")
def index():
    """Main page — shows the search form."""
    return render_template("index.html")


@app.route("/track", methods=["POST"])
def track():
    """
    Processes the form submission.
    Calculates satellite positions and renders results page.
    """

    try:
        # Get form data
        lat       = float(request.form.get("lat",    0))
        lon       = float(request.form.get("lon",    0))
        elev      = float(request.form.get("elev",   0))
        radius    = float(request.form.get("radius", 5000))
        city_name = request.form.get("city", "").strip()

        # Validate coordinates
        if not (-90 <= lat <= 90):
            raise ValueError("Latitude must be between -90 and 90")
        if not (-180 <= lon <= 180):
            raise ValueError("Longitude must be between -180 and 180")

        logger.info(f"Web request: lat={lat}, lon={lon}, elev={elev}")

        # Determine location name for display and database
        if city_name:
            location_name = city_name.title()
        else:
            location_name = f"{lat}°N, {lon}°E"

        # Current time
        now_utc   = datetime.now(timezone.utc)
        utc_str   = now_utc.strftime("%Y-%m-%d %H:%M:%S UTC")
        local_str = get_local_time_at_location(lat, lon, now_utc)

        # Calculate satellite positions
        positions = calculate_satellite_positions(
            SATELLITES, lat, lon, elev
        )

        # Count visible satellites
        visible_count = sum(1 for p in positions if p["altitude"] > 0)

        # Find upcoming passes
        passes_raw = find_next_passes_for_all(
            SATELLITES, lat, lon, elev, hours_ahead=24
        )

        # Format passes for template
        passes = []
        for p in passes_raw:
            aos_dt        = p["aos"].utc_datetime()
            minutes_until = (aos_dt - now_utc).total_seconds() / 60

            if minutes_until < 60:
                time_until = f"in {minutes_until:.0f} min"
            else:
                h = int(minutes_until // 60)
                m = int(minutes_until % 60)
                time_until = f"in {h}h {m:02d}m"

            passes.append({
                "name":          p["name"],
                "aos":           aos_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "duration_min":  p["duration_min"],
                "max_elevation": p["max_elevation"],
                "time_until":    time_until,
            })

        # Save search to database
        save_search(
            latitude         = lat,
            longitude        = lon,
            location_name    = location_name,
            visible_count    = visible_count,
            total_satellites = len(positions),
            passes           = passes_raw,
        )

        # Generate interactive map
        create_satellite_map(
            positions = positions,
            latitude  = lat,
            longitude = lon,
            radius_km = radius,
            filename  = "static/map.html",
        )

        # Serialize positions for JavaScript charts
        positions_for_js = serialize_positions(positions)

        return render_template(
            "results.html",
            positions        = positions,
            positions_for_js = positions_for_js,
            passes           = passes,
            visible_count    = visible_count,
            utc_time         = utc_str,
            local_time       = local_str,
            lat              = lat,
            lon              = lon,
            elev             = elev,
            map_url          = "/static/map.html",
            location_name    = location_name,
        )

    except ValueError as e:
        return render_template("index.html", error=str(e))

    except Exception as e:
        logger.error(f"Web request error: {e}", exc_info=True)
        return render_template("index.html",
                               error=f"Unexpected error: {e}")


@app.route("/api/positions")
def api_positions():
    """
    JSON API endpoint for live satellite position updates.
    Called by JavaScript every 30 seconds.
    Also regenerates the map with fresh positions.

    Query params:
        lat  : observer latitude
        lon  : observer longitude
        elev : observer elevation

    Returns:
        JSON with current satellite positions and time
    """

    try:
        lat  = float(request.args.get("lat",  0))
        lon  = float(request.args.get("lon",  0))
        elev = float(request.args.get("elev", 0))

        # Calculate fresh positions
        positions = calculate_satellite_positions(
            SATELLITES, lat, lon, elev
        )

        now_utc = datetime.now(timezone.utc)

        # Regenerate map with fresh satellite positions
        create_satellite_map(
            positions = positions,
            latitude  = lat,
            longitude = lon,
            radius_km = 5000,
            filename  = "static/map.html",
        )

        # Build JSON-serializable response
        data = {
            "utc_time":      now_utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "local_time":    get_local_time_at_location(lat, lon, now_utc),
            "visible_count": sum(1 for p in positions if p["altitude"] > 0),
            "map_updated":   True,
            "positions": [
                {
                    "name":      p["name"],
                    "altitude":  round(float(p["altitude"]), 1),
                    "azimuth":   round(float(p["azimuth"]), 1),
                    "distance":  round(float(p["distance"]), 0),
                    "height_km": round(float(p["height_km"]), 0),
                    "visible":   bool(p["altitude"] > 0),
                }
                for p in positions
            ],
        }

        return jsonify(data)

    except Exception as e:
        logger.error(f"API error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/history")
def history():
    """Shows search history and statistics page."""
    searches = get_recent_searches(limit=20)
    stats    = get_statistics()
    return render_template(
        "history.html",
        searches = searches,
        stats    = stats,
    )


# ── Run server ────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 55)
    print("   🌐 What's Above Me? — Web Interface")
    print("=" * 55)
    print("   Open in browser: http://localhost:5000")
    print("   History page:    http://localhost:5000/history")
    print("   API endpoint:    http://localhost:5000/api/positions")
    print("   Press Ctrl+C to stop")
    print("=" * 55 + "\n")

    app.run(debug=True, host="0.0.0.0", port=5000)