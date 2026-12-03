"""
main.py
Main entry point for PES Smart Waste Tracker - Phase 1 (Procedural Programming).
Uses in-memory lists and dictionaries with preloaded sample waste records.
"""

from location_operations import initialize_locations, manage_locations_menu
from waste_analysis import (
    category_wise_analysis,
    daily_waste_summary,
    location_wise_analysis,
    waste_collection_statistics,
    weekly_waste_summary,
)
from waste_operations import (
    add_waste_record,
    delete_waste_record,
    initialize_sample_records,
    search_waste_records,
    update_waste_record,
    view_all_records,
)


def display_main_menu():
    """Print the Phase 1 main menu."""
    print("\n========== PES SMART WASTE TRACKER – PHASE 1 ==========\n")
    print("1. Add New Waste Record")
    print("2. View All Waste Records")
    print("3. Search Waste Records")
    print("4. Update Waste Record")
    print("5. Delete Waste Record")
    print("6. Daily Waste Summary")
    print("7. Weekly Waste Summary")
    print("8. Category-wise Analysis")
    print("9. Location-wise Analysis")
    print("10. Waste Collection Statistics")
    print("11. Manage Campus Locations")
    print("0. Exit")
    print("\n=======================================================")


def main():
    """Run the Phase 1 menu-driven console application."""
    waste_records, record_id_counter = initialize_sample_records()
    campus_locations = initialize_locations()

    print("Welcome to PES Smart Waste Tracker (Phase 1 - Procedural).")

    while True:
        display_main_menu()
        try:
            choice = input("Enter your choice (0-11): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting PES Smart Waste Tracker. Goodbye!")
            break

        if choice == "1":
            record_id_counter = add_waste_record(
                waste_records, campus_locations, record_id_counter
            )
        elif choice == "2":
            view_all_records(waste_records)
        elif choice == "3":
            search_waste_records(waste_records, campus_locations)
        elif choice == "4":
            update_waste_record(waste_records, campus_locations)
        elif choice == "5":
            delete_waste_record(waste_records)
        elif choice == "6":
            daily_waste_summary(waste_records)
        elif choice == "7":
            weekly_waste_summary(waste_records)
        elif choice == "8":
            category_wise_analysis(waste_records)
        elif choice == "9":
            location_wise_analysis(waste_records, campus_locations)
        elif choice == "10":
            waste_collection_statistics(waste_records)
        elif choice == "11":
            manage_locations_menu(campus_locations)
        elif choice == "0":
            print("Thank you for using PES Smart Waste Tracker (Phase 1). Goodbye!")
            break
        else:
            print("Error: Invalid menu option. Please enter a number from 0 to 11.")


if __name__ == "__main__":
    main()
