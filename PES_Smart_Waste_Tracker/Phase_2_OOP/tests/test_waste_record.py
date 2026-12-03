"""
test_waste_record.py
Tests OOP concepts: Abstraction, Encapsulation, Inheritance,
Method Overriding, Polymorphism, and Exception Handling.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models.food_waste import FoodWaste
from models.other_waste import OtherWaste
from models.paper_waste import PaperWaste
from models.plastic_waste import PlasticWaste
from models.waste_record import WasteRecord


class TestWasteRecordOOP(unittest.TestCase):
    """Verify WasteRecord hierarchy and validation rules."""

    def test_abstraction_prevents_base_instantiation(self):
        with self.assertRaises(TypeError):
            WasteRecord(
                "WR001", "Cafeteria", 5.0, "02-12-2026", "Ramesh", "Wet"
            )

    def test_inheritance_and_polymorphism(self):
        records = [
            FoodWaste("WR001", "Cafeteria", 10.5, "02-12-2026", "Ramesh", "Wet"),
            PaperWaste("WR002", "Library", 4.25, "02-12-2026", "Suresh", "Dry"),
            PlasticWaste("WR003", "Hostel", 3.0, "02-12-2026", "Anita", "Dry"),
            OtherWaste("WR004", "Academic Block", 2.75, "02-12-2026", "Kiran", "Sanitary"),
        ]
        expected_categories = ["Food", "Paper Waste", "Plastic", "Other"]
        for rec, expected_cat in zip(records, expected_categories):
            self.assertIsInstance(rec, WasteRecord)
            self.assertEqual(rec.get_category(), expected_cat)
            self.assertIn(expected_cat, rec.display_record())
            self.assertIn("Note:", rec.display_record())

        total_weight = sum(rec.calculate_weight() for rec in records)
        self.assertEqual(total_weight, 20.5)

    def test_encapsulation_and_validation_errors(self):
        with self.assertRaises(ValueError):
            FoodWaste("WR001", "Cafeteria", -2.0, "02-12-2026", "Ramesh", "Wet")

        with self.assertRaises(ValueError):
            FoodWaste("WR001", "Cafeteria", 0, "02-12-2026", "Ramesh", "Wet")

        with self.assertRaises(ValueError):
            PaperWaste("WR002", "Library", 3.0, "30-02-2026", "Suresh", "Dry")

        with self.assertRaises(ValueError):
            PaperWaste("WR002", "Library", 3.0, "2026-12-02", "Suresh", "Dry")

        with self.assertRaises(ValueError):
            PlasticWaste("WR003", "Hostel", 3.0, "02-12-2026", "12345", "Dry")

        with self.assertRaises(ValueError):
            OtherWaste("WR004", "Hostel", 3.0, "02-12-2026", "Anita", "InvalidStream")

        rec = FoodWaste("wr005", "Cafeteria", 5.567, "02-12-2026", "Ramesh", "wet")
        self.assertEqual(rec.record_id, "WR005")
        self.assertEqual(rec.calculate_weight(), 5.57)
        self.assertEqual(rec.segregation_stream, "Wet")


if __name__ == "__main__":
    unittest.main()
