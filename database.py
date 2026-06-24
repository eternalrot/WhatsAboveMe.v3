# database.py
# SQLite database module for What's Above Me?
# Stores search history and satellite pass records.

import sqlite3
import logging
from datetime import datetime, timezone
from contextlib import contextmanager

logger = logging.getLogger("satellite_tracker")

# Database file path
DB_PATH = "database.db"


# ─────────────────────────────────────────────────────────
# CONNECTION MANAGEMENT
# ─────────────────────────────────────────────────────────

@contextmanager
def get_connection():
    """
    Context manager for database connections.
    Automatically commits on success and rolls back on error.

    Usage:
        with get_connection() as conn:
            conn.execute("SELECT ...")

    The @contextmanager decorator turns a generator function
    into a context manager (used with 'with' statement).
    """

    conn = sqlite3.connect(DB_PATH)

    # Return rows as dictionaries instead of tuples
    # This lets us access columns by name: row["latitude"]
    conn.row_factory = sqlite3.Row

    try:
        yield conn
        conn.commit()     # save changes if no error
    except Exception as e:
        conn.rollback()   # undo changes if error occurred
        logger.error(f"Database error: {e}")
        raise
    finally:
        conn.close()      # always close connection


# ─────────────────────────────────────────────────────────
# INITIALIZATION
# ─────────────────────────────────────────────────────────

def init_database() -> None:
    """
    Creates database tables if they don't exist yet.
    Safe to call multiple times — uses IF NOT EXISTS.
    """

    with get_connection() as conn:

        # Table 1: searches — one row per user request
        conn.execute("""
            CREATE TABLE IF NOT EXISTS searches (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp        TEXT    NOT NULL,
                latitude         REAL    NOT NULL,
                longitude        REAL    NOT NULL,
                location_name    TEXT,
                visible_count    INTEGER DEFAULT 0,
                total_satellites INTEGER DEFAULT 0
            )
        """)

        # Table 2: passes — one row per satellite pass found
        # search_id links each pass to its parent search
        conn.execute("""
            CREATE TABLE IF NOT EXISTS passes (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                search_id      INTEGER NOT NULL,
                satellite_name TEXT    NOT NULL,
                aos_time       TEXT    NOT NULL,
                max_elevation  REAL    NOT NULL,
                duration_min   REAL    NOT NULL,
                FOREIGN KEY (search_id) REFERENCES searches(id)
            )
        """)

    logger.info("Database initialized")
    print("  ✅ Database ready: database.db")

    logger.info("Database initialized")

    # Verify tables were created successfully
    with get_connection() as conn:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        table_names = [t[0] for t in tables]
        print(f"  ✅ Database ready — tables: {table_names}")


# ─────────────────────────────────────────────────────────
# WRITE OPERATIONS
# ─────────────────────────────────────────────────────────

def save_search(
    latitude:         float,
    longitude:        float,
    location_name:    str,
    visible_count:    int,
    total_satellites: int,
    passes:           list,
) -> int:
    """
    Saves a search and its satellite passes to the database.

    Args:
        latitude         : observer latitude
        longitude        : observer longitude
        location_name    : city name or coordinate string
        visible_count    : how many satellites were visible
        total_satellites : total satellites tracked
        passes           : list of pass dicts from the tracker

    Returns:
        search_id: the ID of the newly created search record
    """

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    with get_connection() as conn:

        # Insert the search record
        cursor = conn.execute("""
            INSERT INTO searches
                (timestamp, latitude, longitude, location_name,
                 visible_count, total_satellites)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (timestamp, latitude, longitude, location_name,
              visible_count, total_satellites))

        # lastrowid gives us the auto-generated ID
        search_id = cursor.lastrowid

        # Insert each satellite pass linked to this search
        for p in passes:
            # Convert Skyfield Time object to string for SQLite
            # Skyfield Time has .utc_datetime() method
            # Regular strings pass through unchanged
            if hasattr(p["aos"], "utc_datetime"):
                aos_str = p["aos"].utc_datetime().strftime("%Y-%m-%d %H:%M:%S")
            else:
                aos_str = str(p["aos"])

            conn.execute("""
                INSERT INTO passes
                    (search_id, satellite_name, aos_time,
                     max_elevation, duration_min)
                VALUES (?, ?, ?, ?, ?)
            """, (
                search_id,
                p["name"],
                aos_str,
                round(float(p["max_elevation"]), 1),
                round(float(p["duration_min"]), 1),
            ))

    logger.info(
        f"Saved search #{search_id}: {location_name} "
        f"({visible_count} visible, {len(passes)} passes)"
    )
    return search_id


# ─────────────────────────────────────────────────────────
# READ OPERATIONS
# ─────────────────────────────────────────────────────────

def get_recent_searches(limit: int = 20) -> list:
    """
    Returns the most recent searches, newest first.

    Args:
        limit: max number of results to return

    Returns:
        list of dicts with search data
    """

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                id, timestamp, latitude, longitude,
                location_name, visible_count, total_satellites
            FROM searches
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [dict(row) for row in rows]


def get_statistics() -> dict:
    """
    Returns overall usage statistics.

    Returns:
        dict with stats: total searches, most searched location, etc.
    """

    with get_connection() as conn:

        # Total number of searches
        total_searches = conn.execute(
            "SELECT COUNT(*) FROM searches"
        ).fetchone()[0]

        # Most searched location
        top_location = conn.execute("""
            SELECT location_name, COUNT(*) as count
            FROM searches
            WHERE location_name IS NOT NULL
            GROUP BY location_name
            ORDER BY count DESC
            LIMIT 1
        """).fetchone()

        # Most tracked satellite (appears most in passes)
        top_satellite = conn.execute("""
            SELECT satellite_name, COUNT(*) as count
            FROM passes
            GROUP BY satellite_name
            ORDER BY count DESC
            LIMIT 1
        """).fetchone()

        # Average visible satellites per search
        avg_visible = conn.execute(
            "SELECT AVG(visible_count) FROM searches"
        ).fetchone()[0]

        # Best pass ever recorded (highest max elevation)
        best_pass = conn.execute("""
            SELECT p.satellite_name, p.max_elevation,
                   p.aos_time, s.location_name
            FROM passes p
            JOIN searches s ON p.search_id = s.id
            ORDER BY p.max_elevation DESC
            LIMIT 1
        """).fetchone()

    return {
        "total_searches":  total_searches,
        "top_location":    dict(top_location) if top_location else None,
        "top_satellite":   dict(top_satellite) if top_satellite else None,
        "avg_visible":     round(avg_visible, 1) if avg_visible else 0,
        "best_pass":       dict(best_pass) if best_pass else None,
    }


def get_search_by_id(search_id: int) -> dict | None:
    """
    Returns a single search with all its passes.

    Args:
        search_id: ID of the search to fetch

    Returns:
        dict with search data and list of passes, or None
    """

    with get_connection() as conn:
        search = conn.execute("""
            SELECT * FROM searches WHERE id = ?
        """, (search_id,)).fetchone()

        if not search:
            return None

        passes = conn.execute("""
            SELECT * FROM passes
            WHERE search_id = ?
            ORDER BY max_elevation DESC
        """, (search_id,)).fetchall()

    result         = dict(search)
    result["passes"] = [dict(p) for p in passes]
    return result