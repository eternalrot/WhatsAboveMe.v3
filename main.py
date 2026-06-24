# main.py
# Entry point of the application.
# Includes: argparse, save to file, local time, charts, interactive map

import sys
import argparse
import logging
from datetime import datetime, timezone

from satellite_tracker import (
    get_satellites,
    show_satellite_list,
    get_observer_location,
    get_city_coordinates,
    get_local_time_at_location,
    calculate_satellite_positions,
    show_satellite_positions,
    find_nearby_satellites,
    show_nearby_satellites,
    find_next_passes_for_all,
    show_next_passes,
    print_summary_report,
    save_report_json,
    save_report_txt,
    utc_to_local,
    CITY_PRESETS,
)

SEARCH_RADIUS_KM = 5000.0
HOURS_AHEAD      = 24

logger = logging.getLogger("satellite_tracker")


def parse_arguments():
    """
    Defines and parses command-line arguments.

    Usage examples:
        python main.py
        python main.py --city Warsaw
        python main.py --lat 52.23 --lon 21.01 --elev 100
        python main.py --city Tokyo --save json
        python main.py --city London --plot
        python main.py --city Warsaw --map
        python main.py --city Warsaw --plot --map --save both
        python main.py --cities
    """

    parser = argparse.ArgumentParser(
        prog="main.py",
        description="🛰️  What's Above Me? — Satellite Tracker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                               interactive mode
  python main.py --city Warsaw                 use preset city
  python main.py --lat 52.23 --lon 21.01       use coordinates
  python main.py --city Tokyo --save json      save JSON report
  python main.py --city London --plot          show charts
  python main.py --city Warsaw --map           open interactive map
  python main.py --city Warsaw --plot --map --save both
  python main.py --cities                      list all cities
        """
    )

    # Location arguments — mutually exclusive (can't use both)
    location = parser.add_mutually_exclusive_group()
    location.add_argument(
        "--city",
        type=str,
        metavar="NAME",
        help="Use a preset city (e.g. Warsaw, Tokyo, London)"
    )
    location.add_argument(
        "--lat",
        type=float,
        metavar="DEGREES",
        help="Latitude in degrees (-90 to 90)"
    )

    parser.add_argument(
        "--lon",
        type=float,
        metavar="DEGREES",
        help="Longitude in degrees (-180 to 180). Required with --lat"
    )
    parser.add_argument(
        "--elev",
        type=float,
        metavar="METERS",
        default=0.0,
        help="Elevation in meters above sea level (default: 0)"
    )

    # Save report
    parser.add_argument(
        "--save",
        choices=["json", "txt", "both"],
        metavar="FORMAT",
        help="Save report to file: json, txt, or both"
    )

    # Show matplotlib charts
    parser.add_argument(
        "--plot",
        action="store_true",
        help="Show matplotlib charts (sky map + distance chart)"
    )

    # Generate interactive HTML map
    parser.add_argument(
        "--map",
        action="store_true",
        help="Generate interactive HTML satellite map"
    )

    # List all preset cities
    parser.add_argument(
        "--cities",
        action="store_true",
        help="Show all available preset cities and exit"
    )

    return parser.parse_args()


def show_cities():
    """Prints all available city presets."""

    print("\n" + "=" * 50)
    print("   🌍 AVAILABLE CITY PRESETS")
    print("=" * 50)

    for city, (lat, lon, elev) in CITY_PRESETS.items():
        print(f"  {city:<15} {lat:>8.4f}°N  {lon:>9.4f}°E")

    print("=" * 50)
    print("  Usage: python main.py --city tokyo")
    print("=" * 50)


def main():
    print("=" * 65)
    print("   🛰️  What's Above Me? — Satellite Tracker")
    print("=" * 65)

    now_utc = datetime.now(timezone.utc)
    print(f"  🕐 UTC   : {now_utc.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print("=" * 65)

    logger.info("=" * 40)
    logger.info("Application started")

    try:
        # Parse command-line arguments
        args = parse_arguments()

        # --cities: show preset list and exit
        if args.cities:
            show_cities()
            return

        # Step 1: Load satellites
        satellites = get_satellites()
        show_satellite_list(satellites)

        # Step 2: Determine observer location
        if args.city:
            coords = get_city_coordinates(args.city)
            if not coords:
                print(f"\n  ❌ City '{args.city}' not found.")
                print("  Run: python main.py --cities  to see available cities")
                sys.exit(1)
            latitude, longitude, elevation = coords
            print(f"\n  📍 Using preset : {args.city.title()}")
            print(f"  ✅ Location      : {latitude}°N, {longitude}°E, {elevation}m")
            local_time = get_local_time_at_location(latitude, longitude)
            print(f"  🌍 Local time    : {local_time}")

        elif args.lat is not None:
            if args.lon is None:
                print("  ❌ --lon is required when using --lat")
                sys.exit(1)
            latitude  = args.lat
            longitude = args.lon
            elevation = args.elev
            print(f"\n  📍 Using coordinates from arguments")
            print(f"  ✅ Location      : {latitude}°N, {longitude}°E, {elevation}m")
            local_time = get_local_time_at_location(latitude, longitude)
            print(f"  🌍 Local time    : {local_time}")

        else:
            # Interactive mode
            latitude, longitude, elevation = get_observer_location()
            local_time = get_local_time_at_location(latitude, longitude)
            print(f"  🌍 Local time    : {local_time}")

        # Step 3: Calculate current positions
        print("\n⚙️  Calculating satellite positions...")
        positions = calculate_satellite_positions(
            satellites, latitude, longitude, elevation
        )
        show_satellite_positions(positions)

        # Step 4: Nearby satellites
        nearby = find_nearby_satellites(
            positions, max_distance_km=SEARCH_RADIUS_KM
        )
        show_nearby_satellites(nearby, max_distance_km=SEARCH_RADIUS_KM)

        # Step 5: Upcoming passes
        passes = find_next_passes_for_all(
            satellites, latitude, longitude, elevation,
            hours_ahead=HOURS_AHEAD
        )
        show_next_passes(passes, hours_ahead=HOURS_AHEAD)

        # Step 6: Summary report
        print_summary_report(
            positions   = positions,
            nearby      = nearby,
            passes      = passes,
            latitude    = latitude,
            longitude   = longitude,
            elevation   = elevation,
            radius_km   = SEARCH_RADIUS_KM,
            hours_ahead = HOURS_AHEAD,
        )

        # Step 7: Save report if requested
        if args.save:
            print("\n  💾 Saving report...")

            if args.save in ("json", "both"):
                fname = save_report_json(
                    positions, passes, latitude, longitude, elevation
                )
                print(f"  ✅ JSON saved : {fname}")

            if args.save in ("txt", "both"):
                fname = save_report_txt(
                    positions, passes, latitude, longitude, elevation
                )
                print(f"  ✅ TXT saved  : {fname}")

        # Step 8: Show matplotlib charts if requested
        if args.plot:
            try:
                import matplotlib.pyplot as plt
                from visualizer import plot_sky_map, plot_distance_chart
                print("\n  📊 Generating charts...")
                city_label = args.city.title() if args.city else f"{latitude}°N"
                plot_sky_map(positions, location_name=city_label)
                plot_distance_chart(positions)
                plt.show()  # opens both windows simultaneously
            except ImportError:
                print("  ❌ visualizer.py not found or matplotlib not installed")

        # Step 9: Generate interactive map if requested
        if args.map:
            try:
                import webbrowser
                import os
                from visualizer import create_satellite_map
                print("\n  🗺️  Generating interactive map...")
                fname = create_satellite_map(
                    positions = positions,
                    latitude  = latitude,
                    longitude = longitude,
                    radius_km = SEARCH_RADIUS_KM,
                )
                # Auto-open in default browser
                webbrowser.open(f"file:///{os.path.abspath(fname)}")
            except ImportError:
                print("  ❌ folium not installed: pip install folium")

        logger.info("Application finished successfully")

    except KeyboardInterrupt:
        print("\n\n  👋 Interrupted by user. Goodbye!")
        logger.info("Interrupted by user (Ctrl+C)")
        sys.exit(0)

    except Exception as e:
        print(f"\n  ❌ Unexpected error: {e}")
        print("  📄 Check app.log for details")
        logger.critical(f"Unhandled exception: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()