"""
test_waste_analyzer.py
Tests analytical calculations, reports, weekly comparison, insights,
comparative scoring, and file export in Phase 2.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from analytics.report_generator import ReportGenerator
from analytics.waste_analyzer import WasteAnalyzer
from database.database_manager import DatabaseManager
from managers.location_manager import LocationManager
from managers.waste_manager import WasteManager


class TestWasteAnalyzerAndReporter(unittest.TestCase):
    """Verify WasteAnalyzer and ReportGenerator calculations."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_analytics.db")
        self.reports_dir = os.path.join(self.temp_dir.name, "reports")
        self.db = DatabaseManager(db_path=self.db_path)
        self.loc_mgr = LocationManager(self.db)
        self.waste_mgr = WasteManager(self.db, self.loc_mgr)
        self.analyzer = WasteAnalyzer(self.waste_mgr, self.loc_mgr)
        self.reporter = ReportGenerator(
            self.analyzer, self.waste_mgr, reports_dir=self.reports_dir
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_empty_database_handling(self):
        self.assertEqual(self.analyzer.calculate_total_waste(), 0.0)
        self.assertEqual(self.analyzer.calculate_average_weight(), 0.0)
        self.assertIsNone(self.analyzer.calculate_waste_performance_score())
        self.assertEqual(
            self.reporter.format_category_report(),
            self.analyzer.EMPTY_RECORDS_MSG,
        )

    def test_reports_comparison_and_insights(self):
        # Previous week: 23-11-2026 (Mon) to 29-11-2026 (Sun) -> 20.0 kg
        self.waste_mgr.add_record(
            "Cafeteria", "Food", 20.0, "25-11-2026", "Ramesh", "Wet"
        )
        # Current week: 30-11-2026 (Mon) to 06-12-2026 (Sun) -> 15.0 kg
        self.waste_mgr.add_record(
            "Cafeteria", "Food", 10.0, "01-12-2026", "Ramesh", "Wet"
        )
        self.waste_mgr.add_record(
            "Library", "Paper Waste", 3.0, "02-12-2026", "Suresh", "Dry"
        )
        self.waste_mgr.add_record(
            "Hostel", "Other", 2.0, "02-12-2026", "Anita", "Special Care"
        )

        self.assertEqual(self.analyzer.calculate_total_waste(), 35.0)
        self.assertEqual(self.analyzer.calculate_average_weight(), 8.75)

        daily = self.analyzer.generate_daily_report("02-12-2026")
        self.assertEqual(daily["collection_count"], 2)
        self.assertEqual(daily["total_weight"], 5.0)

        weekly = self.analyzer.generate_weekly_report("02-12-2026")
        self.assertEqual(weekly["week_start"], "30-11-2026")
        self.assertEqual(weekly["week_end"], "06-12-2026")
        self.assertEqual(weekly["total_weight"], 15.0)
        self.assertEqual(weekly["food_waste"], 10.0)
        self.assertEqual(weekly["paper_waste"], 3.0)
        self.assertEqual(weekly["other_waste"], 2.0)

        monthly = self.analyzer.generate_monthly_report("12-2026")
        self.assertEqual(monthly["collection_count"], 3)
        self.assertEqual(monthly["total_weight"], 15.0)

        loc_data = self.analyzer.calculate_location_wise_waste()
        self.assertEqual(loc_data["highest_locations"], ["Cafeteria"])
        self.assertEqual(loc_data["highest_weight"], 30.0)

        comp = self.analyzer.compare_weekly_waste("02-12-2026")
        self.assertEqual(comp["previous_total"], 20.0)
        self.assertEqual(comp["current_total"], 15.0)
        self.assertEqual(comp["difference"], -5.0)
        self.assertEqual(comp["percentage_change"], -25.0)
        self.assertEqual(comp["trend_label"], "Decrease of 25.00%")

        seg = self.analyzer.analyze_segregation_streams()
        self.assertEqual(seg["streams"]["Wet"]["weight"], 30.0)
        self.assertEqual(seg["streams"]["Dry"]["weight"], 3.0)
        self.assertEqual(seg["streams"]["Special Care"]["weight"], 2.0)

        insights = self.analyzer.generate_waste_reduction_insights()
        self.assertTrue(len(insights["measured_results"]) >= 2)
        self.assertTrue(len(insights["recommendations"]) >= 2)

        score = self.analyzer.calculate_waste_performance_score("02-12-2026")
        # Trend: 25 + (20-15)/20 * 25 = 31.25; Recoverable share: 33/35 * 50 = 47.14
        self.assertEqual(score["trend_score"], 31.25)
        self.assertEqual(score["stream_score"], 47.14)
        self.assertEqual(score["total_score"], 78.39)

        # Export CSV and TXT
        csv_path = self.reporter.export_records_csv(self.waste_mgr.view_all_records())
        txt_path = self.reporter.export_text_report(
            "stats", self.reporter.format_statistics_report("02-12-2026")
        )
        self.assertTrue(os.path.exists(csv_path))
        self.assertTrue(os.path.exists(txt_path))


if __name__ == "__main__":
    unittest.main()
