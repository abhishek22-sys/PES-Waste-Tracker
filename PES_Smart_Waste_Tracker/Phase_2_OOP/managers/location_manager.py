

import sqlite3


class LocationManager:
    """Manages campus locations persisted in SQLite."""

    def __init__(self, db_manager):
        """Initialize LocationManager with a DatabaseManager instance."""
        self._db = db_manager

    def view_locations(self):
        """Return all configured campus locations from the database."""
        return self._db.fetch_all_locations()

    def get_location_by_id(self, location_id):
        """Return location dict for `location_id`, or None."""
        try:
            loc_id = int(location_id)
        except (ValueError, TypeError):
            return None
        return self._db.fetch_location_by_id(loc_id)

    def get_location_by_name(self, location_name):
        """Return location dict matching `location_name` (case-insensitive), or None."""
        if not location_name or not str(location_name).strip():
            return None
        return self._db.fetch_location_by_name(str(location_name).strip())

    def add_location(self, location_name):
        """Validate and add a new campus location. Returns created location dict."""
        cleaned = self._validate_location_name(location_name)
        if self.get_location_by_name(cleaned) is not None:
            raise ValueError(f"Error: Campus location '{cleaned}' already exists.")

        try:
            new_id = self._db.insert_location(cleaned)
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Error: Campus location '{cleaned}' already exists.") from exc

        return {"location_id": new_id, "location_name": cleaned}

    def update_location(self, location_id, new_name):
        """Update an existing campus location name after validation."""
        existing = self.get_location_by_id(location_id)
        if existing is None:
            raise ValueError(f"Error: Location ID '{location_id}' not found.")

        cleaned = self._validate_location_name(new_name)
        duplicate = self.get_location_by_name(cleaned)
        if duplicate is not None and duplicate["location_id"] != existing["location_id"]:
            raise ValueError(f"Error: Campus location '{cleaned}' already exists.")

        self._db.update_location(existing["location_id"], cleaned)
        return {"location_id": existing["location_id"], "location_name": cleaned}

    def delete_location(self, location_id):
        """
        Delete a campus location only if it is not associated with any waste records.
        """
        existing = self.get_location_by_id(location_id)
        if existing is None:
            raise ValueError(f"Error: Location ID '{location_id}' not found.")

        associated_count = self._db.count_records_for_location(existing["location_id"])
        if associated_count > 0:
            raise ValueError(
                f"Error: Cannot delete '{existing['location_name']}'. "
                f"It is associated with {associated_count} existing waste record(s)."
            )

        try:
            deleted = self._db.delete_location(existing["location_id"])
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Error: Cannot delete '{existing['location_name']}' because records reference it."
            ) from exc

        if deleted == 0:
            raise ValueError(f"Error: Location ID '{location_id}' could not be deleted.")
        return existing["location_name"]

    @staticmethod
    def _validate_location_name(location_name):
        """Validate non-empty location name of at least 2 characters."""
        if not location_name or not str(location_name).strip():
            raise ValueError("Error: Location name cannot be empty.")
        cleaned = " ".join(str(location_name).strip().split())
        if len(cleaned) < 2:
            raise ValueError("Error: Location name must be at least 2 characters long.")
        return cleaned
