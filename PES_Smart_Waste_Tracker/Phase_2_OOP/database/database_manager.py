"""
database_manager.py
DatabaseManager handles SQLite connections, schema initialization,
foreign key enforcement, and parameterized CRUD queries.
"""

from contextlib import contextmanager
import os
import sqlite3


DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "pes_waste_tracker.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")

# Configurable initial sample campus locations.
DEFAULT_LOCATIONS = [
    "Academic Block",
    "Library",
    "Cafeteria",
    "Hostel",
    "Parking Area",
    "Administrative Block",
    "Food Court",
]

# Initial sample waste records (DD-MM-YYYY dates) seeded on first database creation.
SAMPLE_WASTE_RECORDS = [
    ("WR001", "Cafeteria", "Food", 18.5, "24-11-2026", "Ramesh", "Wet"),
    ("WR002", "Library", "Paper Waste", 6.0, "25-11-2026", "Suresh", "Dry"),
    ("WR003", "Hostel", "Plastic", 4.5, "27-11-2026", "Anita", "Dry"),
    ("WR004", "Academic Block", "Other", 3.0, "28-11-2026", "Kiran", "Sanitary"),
    ("WR005", "Cafeteria", "Food", 14.0, "30-11-2026", "Ramesh", "Wet"),
    ("WR006", "Food Court", "Plastic", 5.5, "01-12-2026", "Priya", "Dry"),
    ("WR007", "Administrative Block", "Paper Waste", 4.25, "02-12-2026", "Suresh", "Dry"),
    ("WR008", "Hostel", "Other", 2.25, "02-12-2026", "Anita", "Special Care"),
]


class DatabaseManager:
    """Encapsulates all SQLite database operations using parameterized SQL."""

    def __init__(self, db_path=None, seed_locations=True, seed_sample_records=False):
        """Initialize DatabaseManager with target SQLite path and ensure schema exists."""
        self._db_path = db_path or DEFAULT_DB_PATH
        self._schema_path = SCHEMA_PATH
        self.initialize_database(
            seed_locations=seed_locations,
            seed_sample_records=seed_sample_records,
        )

    @property
    def db_path(self):
        return self._db_path

    @contextmanager
    def get_connection(self):
        """Provide a SQLite connection with foreign key enforcement enabled."""
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON;")
            yield conn
            conn.commit()
        except sqlite3.Error:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_database(self, seed_locations=True, seed_sample_records=False):
        """Create tables from schema.sql and optionally seed initial locations/records."""
        db_existed = (
            self._db_path != ":memory:"
            and os.path.exists(self._db_path)
            and os.path.getsize(self._db_path) > 0
        )
        with open(self._schema_path, "r", encoding="utf-8") as schema_file:
            schema_sql = schema_file.read()

        with self.get_connection() as conn:
            conn.executescript(schema_sql)
            # Re-enable foreign keys after executescript
            conn.execute("PRAGMA foreign_keys = ON;")

            if seed_locations:
                cursor = conn.execute("SELECT COUNT(*) AS cnt FROM campus_locations")
                if cursor.fetchone()["cnt"] == 0:
                    conn.executemany(
                        "INSERT INTO campus_locations (location_name) VALUES (?)",
                        [(loc,) for loc in DEFAULT_LOCATIONS],
                    )

            if seed_sample_records and not db_existed:
                rec_cnt = conn.execute(
                    "SELECT COUNT(*) AS cnt FROM waste_records"
                ).fetchone()["cnt"]
                if rec_cnt == 0:
                    loc_rows = conn.execute(
                        "SELECT location_id, location_name FROM campus_locations"
                    ).fetchall()
                    loc_map = {row["location_name"]: row["location_id"] for row in loc_rows}
                    rows_to_insert = [
                        (rec_id, loc_map[loc_name], cat, weight, c_date, collector, stream)
                        for rec_id, loc_name, cat, weight, c_date, collector, stream in SAMPLE_WASTE_RECORDS
                        if loc_name in loc_map
                    ]
                    conn.executemany(
                        """
                        INSERT INTO waste_records (
                            record_id, location_id, category, weight,
                            collection_date, collector_name, segregation_stream
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        rows_to_insert,
                    )

    # ---- Campus Locations Queries ----

    def insert_location(self, location_name):
        """Insert a new campus location and return its location_id."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO campus_locations (location_name) VALUES (?)",
                (location_name,),
            )
            return cursor.lastrowid

    def fetch_all_locations(self):
        """Return all campus locations ordered by location_id."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT location_id, location_name FROM campus_locations ORDER BY location_id ASC"
            )
            return [dict(row) for row in cursor.fetchall()]

    def fetch_location_by_id(self, location_id):
        """Return a single location dict by location_id, or None."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT location_id, location_name FROM campus_locations WHERE location_id = ?",
                (location_id,),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def fetch_location_by_name(self, location_name):
        """Return a single location dict matching name case-insensitively, or None."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT location_id, location_name FROM campus_locations "
                "WHERE LOWER(location_name) = LOWER(?)",
                (location_name.strip(),),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_location(self, location_id, new_name):
        """Update the name of a campus location. Returns affected row count."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "UPDATE campus_locations SET location_name = ? WHERE location_id = ?",
                (new_name, location_id),
            )
            return cursor.rowcount

    def count_records_for_location(self, location_id):
        """Return the number of waste records referencing a campus location."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT COUNT(*) AS cnt FROM waste_records WHERE location_id = ?",
                (location_id,),
            )
            return cursor.fetchone()["cnt"]

    def delete_location(self, location_id):
        """Delete a campus location by ID. Returns affected row count."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM campus_locations WHERE location_id = ?",
                (location_id,),
            )
            return cursor.rowcount

    # ---- Waste Records Queries ----

    def insert_waste_record(
        self,
        record_id,
        location_id,
        category,
        weight,
        collection_date,
        collector_name,
        segregation_stream,
    ):
        """Insert a new waste record using a parameterized query."""
        with self.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO waste_records (
                    record_id, location_id, category, weight,
                    collection_date, collector_name, segregation_stream
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record_id,
                    location_id,
                    category,
                    weight,
                    collection_date,
                    collector_name,
                    segregation_stream,
                ),
            )

    def fetch_all_waste_records(self):
        """Retrieve all waste records joined with campus location names."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT
                    w.record_id,
                    w.location_id,
                    l.location_name AS location,
                    w.category,
                    w.weight,
                    w.collection_date,
                    w.collector_name,
                    w.segregation_stream
                FROM waste_records w
                INNER JOIN campus_locations l ON w.location_id = l.location_id
                ORDER BY (
                    substr(w.collection_date, 7, 4) || '-' ||
                    substr(w.collection_date, 4, 2) || '-' ||
                    substr(w.collection_date, 1, 2)
                ) ASC, w.record_id ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

    def fetch_waste_record_by_id(self, record_id):
        """Retrieve a single waste record by record_id, or None."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT
                    w.record_id,
                    w.location_id,
                    l.location_name AS location,
                    w.category,
                    w.weight,
                    w.collection_date,
                    w.collector_name,
                    w.segregation_stream
                FROM waste_records w
                INNER JOIN campus_locations l ON w.location_id = l.location_id
                WHERE UPPER(w.record_id) = UPPER(?)
                """,
                (record_id.strip(),),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def search_waste_records(
        self,
        record_id=None,
        location_name=None,
        category=None,
        collection_date=None,
    ):
        """Search waste records dynamically with parameterized filters."""
        clauses = []
        params = []

        if record_id is not None:
            clauses.append("UPPER(w.record_id) = UPPER(?)")
            params.append(record_id.strip())
        if location_name is not None:
            clauses.append("LOWER(l.location_name) = LOWER(?)")
            params.append(location_name.strip())
        if category is not None:
            clauses.append("LOWER(w.category) = LOWER(?)")
            params.append(category.strip())
        if collection_date is not None:
            clauses.append("w.collection_date = ?")
            params.append(collection_date.strip())

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        query = f"""
            SELECT
                w.record_id,
                w.location_id,
                l.location_name AS location,
                w.category,
                w.weight,
                w.collection_date,
                w.collector_name,
                w.segregation_stream
            FROM waste_records w
            INNER JOIN campus_locations l ON w.location_id = l.location_id
            {where_sql}
            ORDER BY (
                substr(w.collection_date, 7, 4) || '-' ||
                substr(w.collection_date, 4, 2) || '-' ||
                substr(w.collection_date, 1, 2)
            ) ASC, w.record_id ASC
        """
        with self.get_connection() as conn:
            cursor = conn.execute(query, tuple(params))
            return [dict(row) for row in cursor.fetchall()]

    def update_waste_record(
        self,
        record_id,
        location_id,
        category,
        weight,
        collection_date,
        collector_name,
        segregation_stream,
    ):
        """Update an existing waste record in SQLite. Returns affected row count."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE waste_records
                SET location_id = ?,
                    category = ?,
                    weight = ?,
                    collection_date = ?,
                    collector_name = ?,
                    segregation_stream = ?
                WHERE UPPER(record_id) = UPPER(?)
                """,
                (
                    location_id,
                    category,
                    weight,
                    collection_date,
                    collector_name,
                    segregation_stream,
                    record_id.strip(),
                ),
            )
            return cursor.rowcount

    def delete_waste_record(self, record_id):
        """Delete a waste record by record_id. Returns affected row count."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM waste_records WHERE UPPER(record_id) = UPPER(?)",
                (record_id.strip(),),
            )
            return cursor.rowcount

    def fetch_all_record_ids(self):
        """Return all existing record_id strings."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT record_id FROM waste_records")
            return [row["record_id"] for row in cursor.fetchall()]
