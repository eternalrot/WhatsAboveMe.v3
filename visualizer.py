# visualizer.py
# Visualization module — charts and graphs for satellite data.
# Uses matplotlib to create sky maps and distance charts.

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import logging

logger = logging.getLogger("satellite_tracker")


def plot_sky_map(positions: list, location_name: str = "Observer") -> None:
    """
    Plots a polar sky map showing satellite positions above the observer.

    The polar plot works like a radar screen:
        - Center (r=0)   = directly overhead (zenith, 90°)
        - Edge  (r=90°)  = horizon (0°)
        - Angle          = compass direction (azimuth)

    Args:
        positions     : list of satellite position dicts
        location_name : label for the observer location
    """

    fig = plt.figure(figsize=(8, 8))

    # Create a polar axes — perfect for sky maps
    # Polar plots use angle (theta) and radius (r)
    ax = fig.add_subplot(111, projection="polar")

    # Sky map convention:
    # North (0°) at top, going clockwise
    # We set theta_zero_location to "N" and direction to clockwise
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)   # clockwise

    # In sky maps: center = 90° elevation (zenith), edge = 0° (horizon)
    # So we invert: r = 90 - altitude
    ax.set_ylim(0, 90)
    ax.set_yticks([0, 30, 60, 90])
    ax.set_yticklabels(["90°\n(zenith)", "60°", "30°", "0°\n(horizon)"],
                       fontsize=8, color="gray")

    # Compass labels
    ax.set_xticks(np.radians([0, 45, 90, 135, 180, 225, 270, 315]))
    ax.set_xticklabels(["N", "NE", "E", "SE", "S", "SW", "W", "NW"],
                       fontsize=10, fontweight="bold")

    # Style the plot
    ax.set_facecolor("#0a0a1a")   # dark sky background
    fig.patch.set_facecolor("#0d0d2b")
    ax.grid(color="gray", alpha=0.3, linestyle="--")

    # Plot each satellite
    for pos in positions:
        # Convert to polar coordinates
        # azimuth in radians, r = inverted altitude
        theta = np.radians(pos["azimuth"])
        r     = 90 - pos["altitude"]   # invert so zenith is center

        # Satellites above horizon = bright, below = dim
        if pos["altitude"] > 0:
            color  = "#00ff88"   # bright green — visible
            size   = 120
            alpha  = 1.0
            zorder = 5
        else:
            color  = "#4444aa"   # dim blue — below horizon
            size   = 60
            alpha  = 0.5
            zorder = 3

        # Plot the satellite point
        ax.scatter(theta, r, c=color, s=size, alpha=alpha,
                   zorder=zorder, edgecolors="white", linewidths=0.5)

        # Add satellite name label (only for visible satellites)
        if pos["altitude"] > 0:
            # Shorten long names for readability
            name = pos["name"]
            if len(name) > 12:
                name = name[:12] + "…"
            ax.annotate(
                name,
                (theta, r),
                textcoords="offset points",
                xytext=(8, 8),
                fontsize=7,
                color="white",
                alpha=0.9,
            )

    # Add horizon circle
    theta_circle = np.linspace(0, 2 * np.pi, 100)
    ax.plot(theta_circle, [90] * 100, color="cyan", alpha=0.4,
            linestyle="-", linewidth=1.5, label="Horizon")

    # Legend
    visible_patch = mpatches.Patch(color="#00ff88", label="Above horizon")
    hidden_patch  = mpatches.Patch(color="#4444aa", label="Below horizon")
    ax.legend(
        handles=[visible_patch, hidden_patch],
        loc="lower right",
        bbox_to_anchor=(1.3, -0.05),
        facecolor="#1a1a3a",
        edgecolor="gray",
        labelcolor="white",
        fontsize=9,
    )

    # Title
    visible_count = sum(1 for p in positions if p["altitude"] > 0)
    ax.set_title(
        f"🛰️  Sky Map — {location_name}\n"
        f"{visible_count} of {len(positions)} satellites visible",
        color="white",
        fontsize=12,
        fontweight="bold",
        pad=20,
    )

    plt.tight_layout()
    plt.savefig("sky_map.png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    print("  ✅ Sky map saved: sky_map.png")
    logger.info("Sky map plotted and saved")


def plot_distance_chart(positions: list) -> None:
    """
    Plots a horizontal bar chart showing distance to each satellite.

    Args:
        positions: list of satellite position dicts
    """

    # Sort by distance — closest first
    sorted_pos = sorted(positions, key=lambda x: x["distance"])

    names     = [p["name"] for p in sorted_pos]
    distances = [p["distance"] for p in sorted_pos]
    visible   = [p["altitude"] > 0 for p in sorted_pos]

    # Color bars: green = visible, blue = not visible
    colors = ["#00ff88" if v else "#4466cc" for v in visible]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("#0d0d2b")
    ax.set_facecolor("#0a0a1a")

    # Horizontal bar chart
    bars = ax.barh(names, distances, color=colors, edgecolor="white",
                   linewidth=0.5, alpha=0.85)

    # Add distance labels at the end of each bar
    for bar, dist in zip(bars, distances):
        ax.text(
            bar.get_width() + 100,
            bar.get_y() + bar.get_height() / 2,
            f"{dist:,.0f} km",
            va="center",
            fontsize=9,
            color="white",
        )

    # Style
    ax.set_xlabel("Distance from observer (km)", color="white", fontsize=11)
    ax.set_title("🛰️  Satellite Distances", color="white",
                 fontsize=13, fontweight="bold", pad=15)
    ax.tick_params(colors="white")
    ax.spines[:].set_color("gray")
    ax.xaxis.label.set_color("white")

    for label in ax.get_yticklabels():
        label.set_color("white")
        label.set_fontsize(9)

    # Legend
    visible_patch = mpatches.Patch(color="#00ff88", label="Above horizon")
    hidden_patch  = mpatches.Patch(color="#4466cc", label="Below horizon")
    ax.legend(handles=[visible_patch, hidden_patch],
              facecolor="#1a1a3a", edgecolor="gray", labelcolor="white")

    ax.set_xlim(0, max(distances) * 1.15)
    plt.tight_layout()
    plt.savefig("distances.png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    print("  ✅ Distance chart saved: distances.png")
    logger.info("Distance chart plotted and saved")

# ─────────────────────────────────────────────────────────
# Interactive map via folium
# ─────────────────────────────────────────────────────────

def create_satellite_map(
    positions:  list,
    latitude:   float,
    longitude:  float,
    radius_km:  float = 5000.0,
    filename:   str   = "satellite_map.html"
) -> str:
    """
    Creates an interactive HTML map showing satellite positions.

    The map includes:
    - Observer location marker
    - Search radius circle
    - Satellite markers with popups
    - Color coding: green = visible, red = below horizon

    Args:
        positions  : list of satellite position dicts
        latitude   : observer latitude
        longitude  : observer longitude
        radius_km  : search radius to draw on map
        filename   : output HTML filename

    Returns:
        filename of the saved map
    """

    import folium
    from datetime import datetime, timezone

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    # Create base map centered on observer location
    # tiles="CartoDB dark_matter" gives a dark space-like background
    satellite_map = folium.Map(
        location=[latitude, longitude],
        zoom_start=3,
        tiles="CartoDB dark_matter",
        min_zoom=1,
        max_bounds=True,
    )

    # ── Observer marker ───────────────────────────────────
    folium.Marker(
        location=[latitude, longitude],
        popup=folium.Popup(
            f"<b>📍 Observer Location</b><br>"
            f"Lat: {latitude}°N<br>"
            f"Lon: {longitude}°E<br>"
            f"Generated: {now_str}",
            max_width=200,
        ),
        tooltip="📍 You are here",
        icon=folium.Icon(color="blue", icon="home", prefix="fa"),
    ).add_to(satellite_map)

    # ── Search radius circle ──────────────────────────────
    folium.Circle(
        location=[latitude, longitude],
        radius=radius_km * 1000,   # folium uses meters
        color="cyan",
        weight=1,
        fill=True,
        fill_color="cyan",
        fill_opacity=0.03,
        tooltip=f"Search radius: {radius_km:.0f} km",
    ).add_to(satellite_map)

    # ── Satellite markers ─────────────────────────────────
    for pos in positions:
        sat_lat = pos["sat_lat"]
        sat_lon = pos["sat_lon"]

        # Choose color based on visibility
        if pos["altitude"] > 10:
            color   = "green"
            status  = "✅ Clearly visible"
        elif pos["altitude"] > 0:
            color   = "orange"
            status  = "🟡 Near horizon"
        else:
            color   = "red"
            status  = "❌ Below horizon"

        # Get compass direction
        directions = ["N","NE","E","SE","S","SW","W","NW"]
        compass    = directions[int((pos["azimuth"] + 22.5) / 45) % 8]

        # Build popup HTML content
        popup_html = f"""
        <div style="font-family: monospace; min-width: 200px;">
            <b>🛰️ {pos['name']}</b><br>
            <hr style="margin: 4px 0;">
            <b>Status:</b> {status}<br>
            <b>Altitude angle:</b> {pos['altitude']:.1f}°<br>
            <b>Direction:</b> {pos['azimuth']:.1f}° ({compass})<br>
            <b>Distance:</b> {pos['distance']:,.0f} km<br>
            <b>Height above Earth:</b> {pos['height_km']:,.0f} km<br>
            <b>Position:</b> {sat_lat:.2f}°N, {sat_lon:.2f}°E
        </div>
        """

        folium.Marker(
            location=[sat_lat, sat_lon],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=f"🛰️ {pos['name']} | {pos['altitude']:.1f}° | {pos['distance']:,.0f} km",
            icon=folium.Icon(color=color, icon="satellite", prefix="fa"),
        ).add_to(satellite_map)

        # Draw a line from observer to each visible satellite
        if pos["altitude"] > 0:
            folium.PolyLine(
                locations=[
                    [latitude, longitude],
                    [sat_lat, sat_lon],
                ],
                color="lime",
                weight=1,
                opacity=0.4,
                tooltip=f"{pos['name']} — {pos['distance']:,.0f} km",
            ).add_to(satellite_map)

    # ── Map title ─────────────────────────────────────────
    title_html = f"""
    <div style="
        position: fixed;
        top: 10px; left: 50%;
        transform: translateX(-50%);
        z-index: 1000;
        background: rgba(0,0,0,0.7);
        color: white;
        padding: 8px 16px;
        border-radius: 8px;
        font-family: monospace;
        font-size: 14px;
        border: 1px solid #444;
    ">
        🛰️ What's Above Me? &nbsp;|&nbsp;
        {len(positions)} satellites &nbsp;|&nbsp;
        {now_str}
    </div>
    """
    satellite_map.get_root().html.add_child(folium.Element(title_html))

    # Save to HTML file
    satellite_map.save(filename)
    print(f"  ✅ Interactive map saved: {filename}")
    print(f"  🌐 Open in browser: file:///{filename}")
    logger.info(f"Satellite map saved: {filename}")

    return filename