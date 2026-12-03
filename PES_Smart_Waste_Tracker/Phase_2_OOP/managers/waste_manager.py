"""
waste_manager.py
WasteManager coordinates CRUD operations on WasteRecord subclass objects
and persists them via DatabaseManager (Composition).
"""

import sqlite3

from models.food_waste import FoodWaste
from models.other_waste import OtherWaste
from models.paper_waste import PaperWaste
from models.plastic_waste import PlasticWaste
from models.waste_record import WasteRecord


class WasteManager:
    """Manages creation, retrieval, search, update, and deletion of waste records."""

    CATEGORY_CLASS_MAP = {
        "Food": FoodWaste,
        "Paper Waste": PaperWaste,
        "Plastic": PlasticWaste,
        "Other": OtherWaste,
    }

    def __init__(self, db_manager, location_manager):
        """Initialize WasteManager with DatabaseManager and LocationManager."""
        self._db = db_manager
        self._location_manager = location_manager

    def create_record_object(
        self,
        record_id,
        location,
        category,
        weight,
        collection_date,
        collector_name,
        segregation_stream,
    ):
        """
        Instantiate the appropriate WasteRecord subclass based on category.
        Demonstrates polymorphism via a unified WasteRecord interface.
        """
        canonical_category = WasteRecord.match_category(category)
        if canonical_category is None or canonical_category not in self.CATEGORY_CLASS_MAP:
            raise ValueError(
                f"Error: Invalid waste category '{category}'. "
                f"Valid categories: {', '.join(WasteRecord.VALID_CATEGORIES)}."
            )

        record_cls = self.CATEGORY_CLASS_MAP[canonical_category]
        record = record_cls(
            record_id=record_id,
            location=location,
            weight=weight,
            collection_date=collection_date,
            collector_name=collector_name,
            segregation_stream=segregation_stream,
        )
        record.validate_record()
        return record

    def generate_next_record_id(self):
        """
        Generate the next unique record ID (e.g., WR001, WR002)
        by inspecting existing IDs in the database.
        """
        existing_ids = self._db.fetch_all_record_ids()
        existing_set = {rid.upper() for rid in existing_ids}
        max_num = 0
        for rid in existing_ids:
            upper_rid = rid.upper()
            if upper_rid.startswith("WR") and upper_rid[2:].isdigit():
                max_num = max(max_num, int(upper_rid[2:]))

        candidate_num = max_num + 1
        while True:
            candidate = f"WR{candidate_num:03d}"
            if candidate not in existing_set:
                return candidate
            candidate_num += 1

    def add_record(
        self,
        location_name,
        category,
        weight,
        collection_date,
        collector_name,
        segregation_stream,
        record_id=None,
    ):
        """Validate, construct a WasteRecord subclass, and persist it to SQLite."""
        location_row = self._location_manager.get_location_by_name(location_name)
        if location_row is None:
            raise ValueError(f"Error: Campus location '{location_name}' does not exist.")

        assigned_id = (
            str(record_id).strip().upper()
            if record_id is not None
            else self.generate_next_record_id()
        )
        if self._db.fetch_waste_record_by_id(assigned_id) is not None:
            raise ValueError(f"Error: Duplicate record ID '{assigned_id}' is not allowed.")

        record_obj = self.create_record_object(
            record_id=assigned_id,
            location=location_row["location_name"],
            category=category,
            weight=weight,
            collection_date=collection_date,
            collector_name=collector_name,
            segregation_stream=segregation_stream,
        )

        try:
            self._db.insert_waste_record(
                record_id=record_obj.record_id,
                location_id=location_row["location_id"],
                category=record_obj.get_category(),
                weight=record_obj.calculate_weight(),
                collection_date=record_obj.collection_date,
                collector_name=record_obj.collector_name,
                segregation_stream=record_obj.segregation_stream,
            )
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Error: Could not save record '{record_obj.record_id}': {exc}"
            ) from exc

        return record_obj

    def _row_to_record(self, row):
        """Convert a database dictionary row into a WasteRecord subclass instance."""
        return self.create_record_object(
            record_id=row["record_id"],
            location=row["location"],
            category=row["category"],
            weight=row["weight"],
            collection_date=row["collection_date"],
            collector_name=row["collector_name"],
            segregation_stream=row["segregation_stream"],
        )

    def view_all_records(self):
        """Retrieve all waste records from SQLite as WasteRecord subclass objects."""
        rows = self._db.fetch_all_waste_records()
        return [self._row_to_record(row) for row in rows]

    def get_record_by_id(self, record_id):
        """Retrieve a single WasteRecord subclass object by ID, or None."""
        if not record_id or not str(record_id).strip():
            return None
        row = self._db.fetch_waste_record_by_id(str(record_id).strip())
        return self._row_to_record(row) if row else None

    def search_records(
        self,
        record_id=None,
        location_name=None,
        category=None,
        collection_date=None,
    ):
        """Search records by one or more criteria and return WasteRecord objects."""
        if category is not None:
            matched_cat = WasteRecord.match_category(category)
            if matched_cat is None:
                return []
            category = matched_cat

        if collection_date is not None:
            collection_date = WasteRecord.validate_date_value(collection_date)

        rows = self._db.search_waste_records(
            record_id=record_id,
            location_name=location_name,
            category=category,
            collection_date=collection_date,
        )
        return [self._row_to_record(row) for row in rows]

    def update_record(
        self,
        record_id,
        location_name=None,
        category=None,
        weight=None,
        collection_date=None,
        collector_name=None,
        segregation_stream=None,
    ):
        """Update an existing waste record in SQLite and return the updated object."""
        existing = self.get_record_by_id(record_id)
        if existing is None:
            raise ValueError(f"Error: Waste record '{record_id}' not found.")

        target_location_name = (
            location_name if location_name is not None else existing.location
        )
        location_row = self._location_manager.get_location_by_name(target_location_name)
        if location_row is None:
            raise ValueError(
                f"Error: Campus location '{target_location_name}' does not exist."
            )

        updated_obj = self.create_record_object(
            record_id=existing.record_id,
            location=location_row["location_name"],
            category=category if category is not None else existing.get_category(),
            weight=weight if weight is not None else existing.calculate_weight(),
            collection_date=(
                collection_date
                if collection_date is not None
                else existing.collection_date
            ),
            collector_name=(
                collector_name if collector_name is not None else existing.collector_name
            ),
            segregation_stream=(
                segregation_stream
                if segregation_stream is not None
                else existing.segregation_stream
            ),
        )

        affected = self._db.update_waste_record(
            record_id=updated_obj.record_id,
            location_id=location_row["location_id"],
            category=updated_obj.get_category(),
            weight=updated_obj.calculate_weight(),
            collection_date=updated_obj.collection_date,
            collector_name=updated_obj.collector_name,
            segregation_stream=updated_obj.segregation_stream,
        )
        if affected == 0:
            raise ValueError(f"Error: Record '{record_id}' could not be updated.")
        return updated_obj

    def delete_record(self, record_id):
        """Delete a waste record by ID. Returns True if deleted, False if not found."""
        if not record_id or not str(record_id).strip():
            return False
        affected = self._db.delete_waste_record(str(record_id).strip())
        return affected > 0
