PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS campus_locations (
    location_id INTEGER PRIMARY KEY AUTOINCREMENT,
    location_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS waste_records (
    record_id TEXT PRIMARY KEY,
    location_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    weight REAL NOT NULL CHECK (weight > 0),
    collection_date TEXT NOT NULL,
    collector_name TEXT NOT NULL,
    segregation_stream TEXT NOT NULL,
    FOREIGN KEY (location_id) REFERENCES campus_locations(location_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);
