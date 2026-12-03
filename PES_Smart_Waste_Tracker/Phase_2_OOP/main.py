"""
main.py
Main entry point for PES Smart Waste Tracker - Phase 2 (Object-Oriented Programming).
Uses SQLite persistence with an empty initial waste_records table.
"""

from analytics.report_generator import ReportGenerator
from analytics.waste_analyzer import WasteAnalyzer
from database.database_manager import DatabaseManager
from managers.location_manager import LocationManager
from managers.waste_manager import WasteManager
from models.waste_record import WasteRecord


class WasteTrackerCLI:
    """Console menu interface coordinating Phase 2 managers and analytics."""

    def __init__(self, db_path=None, seed_sample_records=True):
        self._db_manager = DatabaseManager(
            db_path=db_path, seed_sample_records=seed_sample_records
        )
        self._location_manager = LocationManager(self._db_manager)
        self._waste_manager = WasteManager(self._db_manager, self._location_manager)
        self._analyzer = WasteAnalyzer(self._waste_manager, self._location_manager)
        self._reporter = ReportGenerator(self._analyzer, self._waste_manager)

    @staticmethod
    def display_main_menu():
        """Print the Phase 2 main menu."""
        print("\n========== PES SMART WASTE TRACKER – PHASE 2 ==========\n")
        print("1. Add New Waste Record")
        print("2. View All Waste Records")
        print("3. Search Waste Records")
        print("4. Update Waste Record")
        print("5. Delete Waste Record")
        print("6. Manage Campus Locations")
        print("7. Daily Waste Report")
        print("8. Weekly Waste Report")
        print("9. Monthly Waste Report")
        print("10. Category-wise Analysis")
        print("11. Location-wise Analysis")
        print("12. Waste Collection Statistics")
        print("13. Compare Current and Previous Week")
        print("14. Segregation Stream Analysis")
        print("15. Export Reports")
        print("0. Exit")
        print("\n=======================================================")

    def _prompt_location(self):
        """Prompt user to pick a valid campus location from SQLite."""
        locations = self._location_manager.view_locations()
        if not locations:
            raise ValueError("Error: No campus locations available. Add a location first.")

        while True:
            print("\nAvailable Campus Locations:")
            for idx, loc in enumerate(locations, start=1):
                print(f"  {idx}. {loc['location_name']}")
            choice = input("Select campus location (number or name): ").strip()
            if not choice:
                print("Error: Selection cannot be empty.")
                continue
            if choice.isdigit():
                pos = int(choice)
                if 1 <= pos <= len(locations):
                    return locations[pos - 1]["location_name"]
                print(f"Error: Enter a number between 1 and {len(locations)}.")
                continue
            matched = self._location_manager.get_location_by_name(choice)
            if matched:
                return matched["location_name"]
            print(f"Error: Campus location '{choice}' not found.")

    @staticmethod
    def _prompt_category():
        """Prompt user to pick a valid waste category."""
        while True:
            print("\nWaste Categories:")
            for idx, cat in enumerate(WasteRecord.VALID_CATEGORIES, start=1):
                print(f"  {idx}. {cat}")
            choice = input("Select waste category (1-4 or name): ").strip()
            matched = WasteRecord.match_category(choice)
            if matched:
                return matched
            print("Error: Invalid waste category. Choose 1-4 or a valid category name.")

    @staticmethod
    def _prompt_stream():
        """Prompt user to pick a valid segregation stream."""
        while True:
            print("\nSegregation Streams:")
            for idx, stream in enumerate(WasteRecord.VALID_STREAMS, start=1):
                print(f"  {idx}. {stream}")
            choice = input("Select segregation stream (1-4 or name): ").strip()
            matched = WasteRecord.match_segregation_stream(choice)
            if matched:
                return matched
            print("Error: Invalid segregation stream. Choose 1-4 or a valid stream name.")

    @staticmethod
    def _prompt_weight():
        """Prompt user for a valid positive weight in kg."""
        while True:
            raw = input("Enter weight in kilograms (kg): ")
            try:
                return WasteRecord.validate_weight_value(raw)
            except ValueError as err:
                print(err)

    @staticmethod
    def _prompt_date(prompt_text="Enter collection date (DD-MM-YYYY): "):
        """Prompt user for a valid DD-MM-YYYY date."""
        while True:
            raw = input(prompt_text)
            try:
                return WasteRecord.validate_date_value(raw)
            except ValueError as err:
                print(err)

    @staticmethod
    def _prompt_collector():
        """Prompt user for a valid collector name."""
        while True:
            raw = input("Enter collector name: ").strip()
            cleaned = " ".join(raw.split())
            if cleaned and any(ch.isalpha() for ch in cleaned):
                return cleaned
            print("Error: Collector name cannot be empty and must contain letters.")

    def handle_add_record(self):
        """Menu 1: Add New Waste Record."""
        print("\n--- Add New Waste Record ---")
        try:
            location = self._prompt_location()
        except ValueError as err:
            print(err)
            return

        category = self._prompt_category()
        weight = self._prompt_weight()
        collection_date = self._prompt_date()
        collector_name = self._prompt_collector()
        stream = self._prompt_stream()

        try:
            saved = self._waste_manager.add_record(
                location_name=location,
                category=category,
                weight=weight,
                collection_date=collection_date,
                collector_name=collector_name,
                segregation_stream=stream,
            )
            print("\nWaste record saved to SQLite successfully!")
            print(f"Generated Record ID: {saved.record_id}")
            print(saved.display_record())
        except ValueError as err:
            print(err)

    def handle_view_all_records(self):
        """Menu 2: View All Waste Records."""
        print("\n--- All Waste Records ---")
        records = self._waste_manager.view_all_records()
        if not records:
            print(self._analyzer.EMPTY_RECORDS_MSG)
            return
        print(self._reporter.format_records_table(records))

    def handle_search_records(self):
        """Menu 3: Search Waste Records."""
        print("\n--- Search Waste Records ---")
        records = self._waste_manager.view_all_records()
        if not records:
            print(self._analyzer.EMPTY_RECORDS_MSG)
            return

        print("1. Search by Record ID")
        print("2. Search by Campus Location")
        print("3. Search by Waste Category")
        print("4. Search by Collection Date")
        print("0. Back to Main Menu")

        choice = input("Choose search criteria: ").strip()
        if choice == "1":
            rid = input("Enter Record ID (e.g., WR001): ").strip()
            results = self._waste_manager.search_records(record_id=rid)
        elif choice == "2":
            loc = self._prompt_location()
            results = self._waste_manager.search_records(location_name=loc)
        elif choice == "3":
            cat = self._prompt_category()
            results = self._waste_manager.search_records(category=cat)
        elif choice == "4":
            date_val = self._prompt_date("Enter collection date (DD-MM-YYYY): ")
            results = self._waste_manager.search_records(collection_date=date_val)
        elif choice == "0":
            return
        else:
            print("Error: Invalid search option.")
            return

        if results:
            print(f"\nFound {len(results)} matching record(s):")
            print(self._reporter.format_records_table(results))
        else:
            print("No matching waste records found.")

    def handle_update_record(self):
        """Menu 4: Update Waste Record."""
        print("\n--- Update Waste Record ---")
        records = self._waste_manager.view_all_records()
        if not records:
            print(self._analyzer.EMPTY_RECORDS_MSG)
            return

        print(self._reporter.format_records_table(records))
        rid = input("Enter Record ID to update: ").strip()
        existing = self._waste_manager.get_record_by_id(rid)
        if existing is None:
            print(f"Error: Waste record '{rid}' not found.")
            return

        print("\nLeave blank / enter 'n' to keep existing values.")
        loc = None
        while True:
            ans = input(f"Update location [{existing.location}]? (y/n): ").strip().lower()
            if ans in ("", "n", "no"):
                break
            if ans in ("y", "yes"):
                loc = self._prompt_location()
                break
            print("Error: Enter 'y' or 'n'.")

        cat = None
        while True:
            ans = input(f"Update category [{existing.get_category()}]? (y/n): ").strip().lower()
            if ans in ("", "n", "no"):
                break
            if ans in ("y", "yes"):
                cat = self._prompt_category()
                break
            print("Error: Enter 'y' or 'n'.")

        weight = None
        while True:
            raw_w = input(f"Weight in kg [{existing.calculate_weight():.2f}]: ").strip()
            if not raw_w:
                break
            try:
                weight = WasteRecord.validate_weight_value(raw_w)
                break
            except ValueError as err:
                print(err)

        c_date = None
        while True:
            raw_d = input(f"Collection date [{existing.collection_date}]: ").strip()
            if not raw_d:
                break
            try:
                c_date = WasteRecord.validate_date_value(raw_d)
                break
            except ValueError as err:
                print(err)

        collector = None
        while True:
            raw_c = input(f"Collector name [{existing.collector_name}]: ").strip()
            if not raw_c:
                break
            cleaned = " ".join(raw_c.split())
            if cleaned and any(ch.isalpha() for ch in cleaned):
                collector = cleaned
                break
            print("Error: Collector name must contain letters.")

        stream = None
        while True:
            ans = input(f"Update stream [{existing.segregation_stream}]? (y/n): ").strip().lower()
            if ans in ("", "n", "no"):
                break
            if ans in ("y", "yes"):
                stream = self._prompt_stream()
                break
            print("Error: Enter 'y' or 'n'.")

        try:
            updated = self._waste_manager.update_record(
                record_id=existing.record_id,
                location_name=loc,
                category=cat,
                weight=weight,
                collection_date=c_date,
                collector_name=collector,
                segregation_stream=stream,
            )
            print(f"\nRecord '{updated.record_id}' updated successfully!")
            print(updated.display_record())
        except ValueError as err:
            print(err)

    def handle_delete_record(self):
        """Menu 5: Delete Waste Record."""
        print("\n--- Delete Waste Record ---")
        records = self._waste_manager.view_all_records()
        if not records:
            print(self._analyzer.EMPTY_RECORDS_MSG)
            return

        print(self._reporter.format_records_table(records))
        rid = input("Enter Record ID to delete: ").strip()
        existing = self._waste_manager.get_record_by_id(rid)
        if existing is None:
            print(f"Error: Waste record '{rid}' not found.")
            return

        print(existing.display_record())
        confirm = input(f"Confirm deletion of '{existing.record_id}'? (y/n): ").strip().lower()
        if confirm in ("y", "yes"):
            if self._waste_manager.delete_record(existing.record_id):
                print(f"Record '{existing.record_id}' deleted successfully.")
            else:
                print("Error: Record could not be deleted.")
        else:
            print("Deletion cancelled.")

    def handle_manage_locations(self):
        """Menu 6: Manage Campus Locations (View, Add, Update, Safe Delete)."""
        while True:
            print("\n--- Manage Campus Locations ---")
            print("1. View Campus Locations")
            print("2. Add New Campus Location")
            print("3. Update Campus Location Name")
            print("4. Delete Campus Location")
            print("0. Back to Main Menu")

            choice = input("Enter your choice: ").strip()
            if choice == "1":
                locs = self._location_manager.view_locations()
                print("\nID  | Campus Location")
                print("----+-------------------------")
                for loc in locs:
                    print(f"{loc['location_id']:<3} | {loc['location_name']}")
            elif choice == "2":
                name = input("Enter new campus location name: ")
                try:
                    created = self._location_manager.add_location(name)
                    print(
                        f"Location '{created['location_name']}' added "
                        f"(ID: {created['location_id']})."
                    )
                except ValueError as err:
                    print(err)
            elif choice == "3":
                locs = self._location_manager.view_locations()
                for loc in locs:
                    print(f"  {loc['location_id']}. {loc['location_name']}")
                loc_id = input("Enter Location ID to update: ").strip()
                new_name = input("Enter new location name: ")
                try:
                    updated = self._location_manager.update_location(loc_id, new_name)
                    print(
                        f"Location ID {updated['location_id']} updated to "
                        f"'{updated['location_name']}'."
                    )
                except ValueError as err:
                    print(err)
            elif choice == "4":
                locs = self._location_manager.view_locations()
                for loc in locs:
                    print(f"  {loc['location_id']}. {loc['location_name']}")
                loc_id = input("Enter Location ID to delete: ").strip()
                try:
                    deleted_name = self._location_manager.delete_location(loc_id)
                    print(f"Location '{deleted_name}' deleted successfully.")
                except ValueError as err:
                    print(err)
            elif choice == "0":
                break
            else:
                print("Error: Invalid option. Choose 0-4.")

    def handle_daily_report(self):
        """Menu 7: Daily Waste Report."""
        print("\n--- Daily Waste Report ---")
        if not self._waste_manager.view_all_records():
            print(self._analyzer.EMPTY_RECORDS_MSG)
            return
        target_date = self._prompt_date("Enter date (DD-MM-YYYY): ")
        print("\n" + self._reporter.format_daily_report(target_date))

    def handle_weekly_report(self):
        """Menu 8: Weekly Waste Report."""
        print("\n--- Weekly Waste Report ---")
        if not self._waste_manager.view_all_records():
            print(self._analyzer.EMPTY_RECORDS_MSG)
            return
        ref_date = self._prompt_date("Enter any date in the target week (DD-MM-YYYY): ")
        print("\n" + self._reporter.format_weekly_report(ref_date))

    def handle_monthly_report(self):
        """Menu 9: Monthly Waste Report."""
        print("\n--- Monthly Waste Report ---")
        if not self._waste_manager.view_all_records():
            print(self._analyzer.EMPTY_RECORDS_MSG)
            return
        while True:
            month_str = input("Enter month (MM-YYYY): ").strip()
            try:
                print("\n" + self._reporter.format_monthly_report(month_str))
                break
            except ValueError as err:
                print(err)

    def handle_category_analysis(self):
        """Menu 10: Category-wise Analysis."""
        print("\n" + self._reporter.format_category_report())

    def handle_location_analysis(self):
        """Menu 11: Location-wise Analysis."""
        print("\n" + self._reporter.format_location_report())

    def handle_statistics(self):
        """Menu 12: Waste Collection Statistics."""
        print("\n" + self._reporter.format_statistics_report())

    def handle_weekly_comparison(self):
        """Menu 13: Compare Current and Previous Week."""
        if not self._waste_manager.view_all_records():
            print("\n" + self._analyzer.EMPTY_RECORDS_MSG)
            return
        custom = input(
            "Press Enter for today's week, or enter a reference date (DD-MM-YYYY): "
        ).strip()
        if not custom:
            print("\n" + self._reporter.format_weekly_comparison_report())
        else:
            try:
                valid_date = WasteRecord.validate_date_value(custom)
                print("\n" + self._reporter.format_weekly_comparison_report(valid_date))
            except ValueError as err:
                print(err)

    def handle_segregation_analysis(self):
        """Menu 14: Segregation Stream Analysis."""
        print("\n" + self._reporter.format_segregation_report())

    def handle_export_reports(self):
        """Menu 15: Export Reports."""
        print("\n--- Export Reports ---")
        records = self._waste_manager.view_all_records()
        if not records:
            print(self._analyzer.EMPTY_RECORDS_MSG)
            return

        print("1. Export All Waste Records (CSV)")
        print("2. Export Overall Statistics & Insights Report (TXT)")
        print("3. Export Category-wise & Location-wise Summary (TXT)")
        print("4. Export Weekly Comparison & Segregation Report (TXT)")
        print("0. Back to Main Menu")

        choice = input("Select export option: ").strip()
        try:
            if choice == "1":
                path = self._reporter.export_records_csv(records)
                print(f"Records exported to CSV: {path}")
            elif choice == "2":
                content = self._reporter.format_statistics_report()
                path = self._reporter.export_text_report("statistics_report", content)
                print(f"Statistics report exported: {path}")
            elif choice == "3":
                content = (
                    self._reporter.format_category_report()
                    + "\n\n"
                    + self._reporter.format_location_report()
                )
                path = self._reporter.export_text_report("category_location_summary", content)
                print(f"Summary report exported: {path}")
            elif choice == "4":
                content = (
                    self._reporter.format_weekly_comparison_report()
                    + "\n\n"
                    + self._reporter.format_segregation_report()
                )
                path = self._reporter.export_text_report("weekly_segregation_report", content)
                print(f"Report exported: {path}")
            elif choice == "0":
                return
            else:
                print("Error: Invalid export option.")
        except (OSError, ValueError) as err:
            print(f"Export failed: {err}")

    def run(self):
        """Run the main Phase 2 menu loop."""
        print("Welcome to PES Smart Waste Tracker (Phase 2 - OOP + SQLite).")
        actions = {
            "1": self.handle_add_record,
            "2": self.handle_view_all_records,
            "3": self.handle_search_records,
            "4": self.handle_update_record,
            "5": self.handle_delete_record,
            "6": self.handle_manage_locations,
            "7": self.handle_daily_report,
            "8": self.handle_weekly_report,
            "9": self.handle_monthly_report,
            "10": self.handle_category_analysis,
            "11": self.handle_location_analysis,
            "12": self.handle_statistics,
            "13": self.handle_weekly_comparison,
            "14": self.handle_segregation_analysis,
            "15": self.handle_export_reports,
        }

        while True:
            self.display_main_menu()
            try:
                choice = input("Enter your choice (0-15): ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting PES Smart Waste Tracker. Goodbye!")
                break

            if choice == "0":
                print("Thank you for using PES Smart Waste Tracker (Phase 2). Goodbye!")
                break
            action = actions.get(choice)
            if action:
                action()
            else:
                print("Error: Invalid menu option. Please enter a number from 0 to 15.")


def main():
    """Application entry point."""
    cli = WasteTrackerCLI()
    cli.run()


if __name__ == "__main__":
    main()
