"""
test_waste_manager.py
Tests SQLite database operations, persistence across restarts,
foreign key constraints, empty DB handling, and CRUD via managers.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database.database_manager import DatabaseManager
from managers.location_manager import LocationManager
from managers.waste_manager import WasteManager
from models.food_waste import FoodWaste
from models.plastic_waste import PlasticWaste


class TestWasteAndLocationManagers(unittest.TestCase):
    """Verify DatabaseManager, LocationManager, and WasteManager integration."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_waste.db")
        self.db = DatabaseManager(db_path=self.db_path)
        self.loc_mgr = LocationManager(self.db)
        self.waste_mgr = WasteManager(self.db, self.loc_mgr)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_starts_with_empty_waste_records_when_unseeded(self):
        self.assertEqual(self.waste_mgr.view_all_records(), [])
        self.assertEqual(len(self.loc_mgr.view_locations()), 7)

    def test_seeds_sample_records_on_fresh_database(self):
        seeded_path = os.path.join(self.temp_dir.name, "seeded.db")
        seeded_db = DatabaseManager(db_path=seeded_path, seed_sample_records=True)
        seeded_loc = LocationManager(seeded_db)
        seeded_waste = WasteManager(seeded_db, seeded_loc)
        records = seeded_waste.view_all_records()
        self.assertEqual(len(records), 8)
        self.assertEqual(records[0].record_id, "WR001")
        self.assertEqual(records[-1].record_id, "WR008")

    def test_insert_retrieve_and_persistence_across_restart(self):
        saved = self.waste_mgr.add_record(
            location_name="Cafeteria",
            category="Food",
            weight=14.5,
            collection_date="02-12-2026",
            collector_name="Ramesh",
            segregation_stream="Wet",
        )
        self.assertEqual(saved.record_id, "WR001")
        self.assertIsInstance(saved, FoodWaste)

        # Simulate application restart with new manager instances pointing to same SQLite file
        restarted_db = DatabaseManager(db_path=self.db_path)
        restarted_loc = LocationManager(restarted_db)
        restarted_waste = WasteManager(restarted_db, restarted_loc)

        records = restarted_waste.view_all_records()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].record_id, "WR001")
        self.assertEqual(records[0].location, "Cafeteria")
        self.assertEqual(records[0].collection_date, "02-12-2026")
        self.assertEqual(records[0].calculate_weight(), 14.5)

    def test_duplicate_record_id_rejected(self):
        self.waste_mgr.add_record(
            "Library", "Paper Waste", 6.0, "02-12-2026", "Suresh", "Dry", record_id="WR010"
        )
        with self.assertRaises(ValueError):
            self.waste_mgr.add_record(
                "Library", "Paper Waste", 4.0, "02-12-2026", "Suresh", "Dry", record_id="WR010"
            )

    def test_search_update_and_delete_record(self):
        self.waste_mgr.add_record(
            "Hostel", "Plastic", 5.0, "01-12-2026", "Anita", "Dry"
        )
        self.waste_mgr.add_record(
            "Library", "Paper Waste", 3.5, "02-12-2026", "Suresh", "Dry"
        )

        found = self.waste_mgr.search_records(location_name="Hostel")
        self.assertEqual(len(found), 1)
        self.assertIsInstance(found[0], PlasticWaste)

        updated = self.waste_mgr.update_record(
            "WR001", category="Food", weight=8.25, segregation_stream="Wet"
        )
        self.assertIsInstance(updated, FoodWaste)
        self.assertEqual(updated.calculate_weight(), 8.25)

        self.assertTrue(self.waste_mgr.delete_record("WR001"))
        self.assertFalse(self.waste_mgr.delete_record("WR999"))
        self.assertIsNone(self.waste_mgr.get_record_by_id("WR001"))

    def test_location_management_and_safe_deletion(self):
        created = self.loc_mgr.add_location("Sports Complex")
        self.assertEqual(created["location_name"], "Sports Complex")

        with self.assertRaises(ValueError):
            self.loc_mgr.add_location("sports complex")

        # Associate a waste record with Sports Complex
        self.waste_mgr.add_record(
            "Sports Complex", "Plastic", 2.5, "02-12-2026", "Kiran", "Dry"
        )
        with self.assertRaises(ValueError):
            self.loc_mgr.delete_location(created["location_id"])

        # Delete associated record first, then location deletion succeeds
        self.waste_mgr.delete_record("WR001")
        deleted_name = self.loc_mgr.delete_location(created["location_id"])
        self.assertEqual(deleted_name, "Sports Complex")


if __name__ == "__main__":
    unittest.main()
