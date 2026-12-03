"""
location_operations.py
Procedural module for managing campus locations in Phase 1.
Note: Initial locations are configurable sample examples for PES University campus,
not verified official waste collection points.
"""

# Configurable initial sample campus locations
DEFAULT_LOCATIONS = [
    "Academic Block",
    "Library",
    "Cafeteria",
    "Hostel",
    "Parking Area",
    "Administrative Block",
    "Food Court",
]


def initialize_locations():
    """Return a fresh list of configurable initial campus locations."""
    return list(DEFAULT_LOCATIONS)


def is_valid_location(location_name, locations):
    """
    Check if a location exists in the configured locations list (case-insensitive).
    Returns the canonical location name if found, otherwise None.
    """
    if not location_name or not location_name.strip():
        return None
    cleaned = location_name.strip().lower()
    for loc in locations:
        if loc.lower() == cleaned:
            return loc
    return None


def view_locations(locations):
    """Display all configured campus locations in a numbered list."""
    print("\n--- Configured Campus Locations ---")
    if not locations:
        print("No campus locations configured.")
        return
    for index, loc in enumerate(locations, start=1):
        print(f"  {index}. {loc}")


def add_location(locations, new_location):
    """
    Validate and add a new campus location to the locations list.
    Returns (success: bool, message: str).
    """
    if not new_location or not new_location.strip():
        return False, "Error: Location name cannot be empty."

    cleaned = " ".join(new_location.strip().split())
    if len(cleaned) < 2:
        return False, "Error: Location name must be at least 2 characters long."

    if is_valid_location(cleaned, locations) is not None:
        return False, f"Error: Location '{cleaned}' already exists."

    locations.append(cleaned)
    return True, f"Campus location '{cleaned}' added successfully."


def select_location(locations):
    """
    Prompt the user to choose a valid campus location by number or exact name.
    Returns the canonical location name.
    """
    if not locations:
        raise ValueError("No campus locations available. Please add a location first.")

    while True:
        view_locations(locations)
        choice = input("Select campus location (enter number or name): ").strip()

        if not choice:
            print("Error: Selection cannot be empty. Please try again.")
            continue

        # Allow selection by list number
        if choice.isdigit():
            index = int(choice)
            if 1 <= index <= len(locations):
                return locations[index - 1]
            print(f"Error: Please enter a number between 1 and {len(locations)}.")
            continue

        # Allow selection by location name
        matched = is_valid_location(choice, locations)
        if matched is not None:
            return matched

        print(f"Error: '{choice}' is not a valid campus location. Please try again.")


def manage_locations_menu(locations):
    """Interactive submenu for viewing and adding campus locations."""
    while True:
        print("\n--- Manage Campus Locations ---")
        print("1. View Campus Locations")
        print("2. Add New Campus Location")
        print("0. Back to Main Menu")

        choice = input("Enter your choice: ").strip()
        if choice == "1":
            view_locations(locations)
        elif choice == "2":
            new_loc = input("Enter new campus location name: ")
            success, message = add_location(locations, new_loc)
            print(message)
        elif choice == "0":
            break
        else:
            print("Error: Invalid menu option. Please enter 0, 1, or 2.")
