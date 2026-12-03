"""
waste_operations.py
Procedural module for CRUD operations, ID generation, and input validation
for waste collection records in Phase 1.
"""

import math
from datetime import datetime

from location_operations import is_valid_location, select_location

WASTE_CATEGORIES = ["Food", "Paper Waste", "Plastic", "Other"]
SEGREGATION_STREAMS = ["Wet", "Dry", "Sanitary", "Special Care"]
EMPTY_RECORDS_MSG = "No waste records found. Please add a record first."


def generate_record_id(records, id_counter):
    """
    Automatically generate a unique record ID (e.g., WR001, WR002).
    Ensures the generated ID does not duplicate any existing record ID.
    Returns (record_id: str, next_counter: int).
    """
    existing_ids = {rec["record_id"] for rec in records}
    counter = id_counter
    while True:
        candidate = f"WR{counter:03d}"
        counter += 1
        if candidate not in existing_ids:
            return candidate, counter


def validate_weight(weight_input):
    """
    Validate that weight is a positive finite number (> 0).
    Returns (is_valid: bool, value_or_error).
    """
    try:
        value = float(str(weight_input).strip())
    except (ValueError, TypeError):
        return False, "Error: Weight must be a valid number."

    if math.isnan(value) or math.isinf(value):
        return False, "Error: Weight must be a finite number."
    if value < 0:
        return False, "Error: Weight cannot be negative."
    if value == 0:
        return False, "Error: Weight cannot be zero. Enter a positive value in kg."

    return True, round(value, 2)


def validate_date(date_input):
    """
    Validate collection date in DD-MM-YYYY format.
    Returns (is_valid: bool, clean_date_or_error).
    """
    if not date_input or not str(date_input).strip():
        return False, "Error: Collection date cannot be empty."

    cleaned = str(date_input).strip()
    try:
        parsed = datetime.strptime(cleaned, "%d-%m-%Y")
        return True, parsed.strftime("%d-%m-%Y")
    except ValueError:
        return False, "Error: Invalid date. Please use DD-MM-YYYY format (e.g., 02-12-2026)."


def initialize_sample_records():
    """Return initial sample waste collection records and the next ID counter."""
    sample_records = [
        {
            "record_id": "WR001",
            "location": "Cafeteria",
            "category": "Food",
            "weight": 18.5,
            "collection_date": "24-11-2026",
            "collector_name": "Ramesh",
            "segregation_stream": "Wet",
        },
        {
            "record_id": "WR002",
            "location": "Library",
            "category": "Paper Waste",
            "weight": 6.0,
            "collection_date": "25-11-2026",
            "collector_name": "Suresh",
            "segregation_stream": "Dry",
        },
        {
            "record_id": "WR003",
            "location": "Hostel",
            "category": "Plastic",
            "weight": 4.5,
            "collection_date": "27-11-2026",
            "collector_name": "Anita",
            "segregation_stream": "Dry",
        },
        {
            "record_id": "WR004",
            "location": "Academic Block",
            "category": "Other",
            "weight": 3.0,
            "collection_date": "28-11-2026",
            "collector_name": "Kiran",
            "segregation_stream": "Sanitary",
        },
        {
            "record_id": "WR005",
            "location": "Cafeteria",
            "category": "Food",
            "weight": 14.0,
            "collection_date": "30-11-2026",
            "collector_name": "Ramesh",
            "segregation_stream": "Wet",
        },
        {
            "record_id": "WR006",
            "location": "Food Court",
            "category": "Plastic",
            "weight": 5.5,
            "collection_date": "01-12-2026",
            "collector_name": "Priya",
            "segregation_stream": "Dry",
        },
        {
            "record_id": "WR007",
            "location": "Administrative Block",
            "category": "Paper Waste",
            "weight": 4.25,
            "collection_date": "02-12-2026",
            "collector_name": "Suresh",
            "segregation_stream": "Dry",
        },
        {
            "record_id": "WR008",
            "location": "Hostel",
            "category": "Other",
            "weight": 2.25,
            "collection_date": "02-12-2026",
            "collector_name": "Anita",
            "segregation_stream": "Special Care",
        },
    ]
    return sample_records, 9


def validate_category(category_input):
    """
    Validate waste category by number (1-4) or name (case-insensitive).
    Returns canonical category name or None.
    """
    if not category_input or not str(category_input).strip():
        return None
    cleaned = str(category_input).strip()

    if cleaned.isdigit():
        idx = int(cleaned)
        if 1 <= idx <= len(WASTE_CATEGORIES):
            return WASTE_CATEGORIES[idx - 1]
        return None

    for cat in WASTE_CATEGORIES:
        if cat.lower() == cleaned.lower():
            return cat
    return None


def validate_segregation_stream(stream_input):
    """
    Validate segregation stream by number (1-4) or name (case-insensitive).
    Returns canonical stream name or None.
    """
    if not stream_input or not str(stream_input).strip():
        return None
    cleaned = str(stream_input).strip()

    if cleaned.isdigit():
        idx = int(cleaned)
        if 1 <= idx <= len(SEGREGATION_STREAMS):
            return SEGREGATION_STREAMS[idx - 1]
        return None

    for stream in SEGREGATION_STREAMS:
        if stream.lower() == cleaned.lower():
            return stream
    return None


def validate_collector_name(name_input):
    """
    Validate collector name is non-empty and contains alphabetic characters.
    Returns (is_valid: bool, clean_name_or_error).
    """
    if not name_input or not str(name_input).strip():
        return False, "Error: Collector name cannot be empty."

    cleaned = " ".join(str(name_input).strip().split())
    if not any(ch.isalpha() for ch in cleaned):
        return False, "Error: Collector name must contain letters."
    return True, cleaned


def select_category():
    """Prompt the user to select a valid waste category."""
    while True:
        print("\nWaste Categories:")
        for idx, cat in enumerate(WASTE_CATEGORIES, start=1):
            print(f"  {idx}. {cat}")
        choice = input("Select waste category (1-4 or name): ").strip()
        matched = validate_category(choice)
        if matched is not None:
            return matched
        print("Error: Invalid waste category. Choose 1-4 or a valid category name.")


def select_segregation_stream():
    """Prompt the user to select a valid segregation stream."""
    while True:
        print("\nSegregation Streams:")
        for idx, stream in enumerate(SEGREGATION_STREAMS, start=1):
            print(f"  {idx}. {stream}")
        choice = input("Select segregation stream (1-4 or name): ").strip()
        matched = validate_segregation_stream(choice)
        if matched is not None:
            return matched
        print("Error: Invalid segregation stream. Choose 1-4 or a valid stream name.")


def prompt_weight():
    """Prompt the user for a valid positive weight in kilograms."""
    while True:
        raw = input("Enter weight in kilograms (kg): ")
        valid, result = validate_weight(raw)
        if valid:
            return result
        print(result)


def prompt_date(prompt_text="Enter collection date (DD-MM-YYYY): "):
    """Prompt the user for a valid date in DD-MM-YYYY format."""
    while True:
        raw = input(prompt_text)
        valid, result = validate_date(raw)
        if valid:
            return result
        print(result)


def prompt_collector_name():
    """Prompt the user for a valid collector name."""
    while True:
        raw = input("Enter collector name: ")
        valid, result = validate_collector_name(raw)
        if valid:
            return result
        print(result)


def create_record(
    records,
    id_counter,
    location,
    category,
    weight,
    collection_date,
    collector_name,
    segregation_stream,
    locations,
    record_id=None,
):
    """
    Validate all fields, prevent duplicate IDs, create a waste record dictionary,
    and append it to `records`.
    Returns (created_record: dict, next_counter: int).
    """
    matched_location = is_valid_location(location, locations)
    if matched_location is None:
        raise ValueError(f"Error: Invalid campus location '{location}'.")

    matched_category = validate_category(category)
    if matched_category is None:
        raise ValueError(f"Error: Invalid waste category '{category}'.")

    valid_w, weight_or_err = validate_weight(weight)
    if not valid_w:
        raise ValueError(weight_or_err)

    valid_d, date_or_err = validate_date(collection_date)
    if not valid_d:
        raise ValueError(date_or_err)

    valid_c, collector_or_err = validate_collector_name(collector_name)
    if not valid_c:
        raise ValueError(collector_or_err)

    matched_stream = validate_segregation_stream(segregation_stream)
    if matched_stream is None:
        raise ValueError(f"Error: Invalid segregation stream '{segregation_stream}'.")

    if record_id is not None:
        clean_id = str(record_id).strip().upper()
        if any(rec["record_id"] == clean_id for rec in records):
            raise ValueError(f"Error: Duplicate record ID '{clean_id}' is not allowed.")
        assigned_id = clean_id
        next_counter = id_counter
    else:
        assigned_id, next_counter = generate_record_id(records, id_counter)

    new_record = {
        "record_id": assigned_id,
        "location": matched_location,
        "category": matched_category,
        "weight": weight_or_err,
        "collection_date": date_or_err,
        "collector_name": collector_or_err,
        "segregation_stream": matched_stream,
    }
    records.append(new_record)
    return new_record, next_counter


def add_waste_record(records, locations, id_counter):
    """Interactive workflow to add a new waste collection record."""
    print("\n--- Add New Waste Record ---")
    if not locations:
        print("Error: No campus locations configured. Add a location first.")
        return id_counter

    location = select_location(locations)
    category = select_category()
    weight = prompt_weight()
    collection_date = prompt_date()
    collector_name = prompt_collector_name()
    segregation_stream = select_segregation_stream()

    try:
        record, next_counter = create_record(
            records,
            id_counter,
            location,
            category,
            weight,
            collection_date,
            collector_name,
            segregation_stream,
            locations,
        )
        print("\nWaste record added successfully!")
        print(f"Generated Record ID: {record['record_id']}")
        display_records_table([record])
        return next_counter
    except ValueError as err:
        print(err)
        return id_counter


def display_records_table(records):
    """Display a list of waste records in a neatly aligned ASCII table."""
    if not records:
        print(EMPTY_RECORDS_MSG)
        return

    header = (
        f"{'ID':<8} | {'Location':<21} | {'Category':<12} | "
        f"{'Weight(kg)':>10} | {'Date':<10} | {'Collector':<16} | {'Stream':<12}"
    )
    separator = "-" * len(header)
    print("\n" + separator)
    print(header)
    print(separator)
    for rec in records:
        print(
            f"{rec['record_id']:<8} | {rec['location']:<21} | {rec['category']:<12} | "
            f"{rec['weight']:>10.2f} | {rec['collection_date']:<10} | "
            f"{rec['collector_name']:<16} | {rec['segregation_stream']:<12}"
        )
    print(separator)


def view_all_records(records):
    """Display all stored waste collection records."""
    print("\n--- All Waste Records ---")
    display_records_table(records)


def find_record_by_id(records, record_id):
    """Return a single record matching `record_id` (case-insensitive), or None."""
    if not record_id:
        return None
    target = str(record_id).strip().upper()
    for rec in records:
        if rec["record_id"].upper() == target:
            return rec
    return None


def search_records_by_id(records, record_id):
    """Return a list containing the matching record ID if found."""
    rec = find_record_by_id(records, record_id)
    return [rec] if rec else []


def search_records_by_location(records, location):
    """Return records matching the given campus location (case-insensitive)."""
    if not location:
        return []
    target = location.strip().lower()
    return [rec for rec in records if rec["location"].lower() == target]


def search_records_by_category(records, category):
    """Return records matching the given waste category (case-insensitive)."""
    matched = validate_category(category)
    if matched is None:
        return []
    return [rec for rec in records if rec["category"] == matched]


def search_records_by_date(records, date_str):
    """Return records matching the given collection date (DD-MM-YYYY)."""
    valid, clean_date = validate_date(date_str)
    if not valid:
        return []
    return [rec for rec in records if rec["collection_date"] == clean_date]


def search_waste_records(records, locations):
    """Interactive search menu for filtering waste records."""
    print("\n--- Search Waste Records ---")
    if not records:
        print(EMPTY_RECORDS_MSG)
        return

    print("1. Search by Record ID")
    print("2. Search by Campus Location")
    print("3. Search by Waste Category")
    print("4. Search by Collection Date")
    print("0. Back to Main Menu")

    choice = input("Choose search criteria: ").strip()
    if choice == "1":
        rec_id = input("Enter Record ID (e.g., WR001): ").strip()
        results = search_records_by_id(records, rec_id)
    elif choice == "2":
        loc = select_location(locations)
        results = search_records_by_location(records, loc)
    elif choice == "3":
        cat = select_category()
        results = search_records_by_category(records, cat)
    elif choice == "4":
        date_val = prompt_date("Enter collection date to search (DD-MM-YYYY): ")
        results = search_records_by_date(records, date_val)
    elif choice == "0":
        return
    else:
        print("Error: Invalid search option.")
        return

    if results:
        print(f"\nFound {len(results)} matching record(s):")
        display_records_table(results)
    else:
        print("No matching waste records found.")


def update_record_by_id(records, record_id, locations, updates):
    """
    Update fields of an existing record identified by `record_id`.
    `updates` is a dict containing any subset of record fields.
    Returns (success: bool, message: str).
    """
    rec = find_record_by_id(records, record_id)
    if rec is None:
        return False, f"Error: Record '{record_id}' not found."

    new_values = {}
    if "location" in updates and updates["location"] is not None:
        matched_loc = is_valid_location(updates["location"], locations)
        if matched_loc is None:
            return False, f"Error: Invalid campus location '{updates['location']}'."
        new_values["location"] = matched_loc

    if "category" in updates and updates["category"] is not None:
        matched_cat = validate_category(updates["category"])
        if matched_cat is None:
            return False, f"Error: Invalid waste category '{updates['category']}'."
        new_values["category"] = matched_cat

    if "weight" in updates and updates["weight"] is not None:
        valid_w, res_w = validate_weight(updates["weight"])
        if not valid_w:
            return False, res_w
        new_values["weight"] = res_w

    if "collection_date" in updates and updates["collection_date"] is not None:
        valid_d, res_d = validate_date(updates["collection_date"])
        if not valid_d:
            return False, res_d
        new_values["collection_date"] = res_d

    if "collector_name" in updates and updates["collector_name"] is not None:
        valid_c, res_c = validate_collector_name(updates["collector_name"])
        if not valid_c:
            return False, res_c
        new_values["collector_name"] = res_c

    if "segregation_stream" in updates and updates["segregation_stream"] is not None:
        matched_s = validate_segregation_stream(updates["segregation_stream"])
        if matched_s is None:
            return False, f"Error: Invalid segregation stream '{updates['segregation_stream']}'."
        new_values["segregation_stream"] = matched_s

    rec.update(new_values)
    return True, f"Record '{rec['record_id']}' updated successfully."


def update_waste_record(records, locations):
    """Interactive workflow to update an existing waste collection record."""
    print("\n--- Update Waste Record ---")
    if not records:
        print(EMPTY_RECORDS_MSG)
        return

    display_records_table(records)
    rec_id = input("Enter Record ID to update: ").strip()
    rec = find_record_by_id(records, rec_id)
    if rec is None:
        print(f"Error: Record '{rec_id}' not found.")
        return

    print("\nLeave input blank and press Enter to keep the existing value.")
    updates = {}

    # Location update
    while True:
        print(f"Current Location: {rec['location']}")
        change_loc = input("Update location? (y/n): ").strip().lower()
        if change_loc in ("", "n", "no"):
            break
        if change_loc in ("y", "yes"):
            updates["location"] = select_location(locations)
            break
        print("Error: Please enter 'y' or 'n'.")

    # Category update
    while True:
        print(f"Current Category: {rec['category']}")
        change_cat = input("Update category? (y/n): ").strip().lower()
        if change_cat in ("", "n", "no"):
            break
        if change_cat in ("y", "yes"):
            updates["category"] = select_category()
            break
        print("Error: Please enter 'y' or 'n'.")

    # Weight update
    while True:
        raw_w = input(f"Weight in kg [{rec['weight']:.2f}]: ").strip()
        if not raw_w:
            break
        valid_w, res_w = validate_weight(raw_w)
        if valid_w:
            updates["weight"] = res_w
            break
        print(res_w)

    # Collection date update
    while True:
        raw_d = input(f"Collection Date (DD-MM-YYYY) [{rec['collection_date']}]: ").strip()
        if not raw_d:
            break
        valid_d, res_d = validate_date(raw_d)
        if valid_d:
            updates["collection_date"] = res_d
            break
        print(res_d)

    # Collector name update
    while True:
        raw_c = input(f"Collector Name [{rec['collector_name']}]: ").strip()
        if not raw_c:
            break
        valid_c, res_c = validate_collector_name(raw_c)
        if valid_c:
            updates["collector_name"] = res_c
            break
        print(res_c)

    # Segregation stream update
    while True:
        print(f"Current Segregation Stream: {rec['segregation_stream']}")
        change_s = input("Update segregation stream? (y/n): ").strip().lower()
        if change_s in ("", "n", "no"):
            break
        if change_s in ("y", "yes"):
            updates["segregation_stream"] = select_segregation_stream()
            break
        print("Error: Please enter 'y' or 'n'.")

    if not updates:
        print("No changes made.")
        return

    success, message = update_record_by_id(records, rec["record_id"], locations, updates)
    print(message)
    if success:
        display_records_table([rec])


def delete_record_by_id(records, record_id):
    """Delete a waste record by ID. Returns deleted record dict or None."""
    rec = find_record_by_id(records, record_id)
    if rec is None:
        return None
    records.remove(rec)
    return rec


def delete_waste_record(records):
    """Interactive workflow to delete a waste record after confirmation."""
    print("\n--- Delete Waste Record ---")
    if not records:
        print(EMPTY_RECORDS_MSG)
        return

    display_records_table(records)
    rec_id = input("Enter Record ID to delete: ").strip()
    rec = find_record_by_id(records, rec_id)
    if rec is None:
        print(f"Error: Record '{rec_id}' not found.")
        return

    display_records_table([rec])
    confirm = input(f"Are you sure you want to delete record '{rec['record_id']}'? (y/n): ").strip().lower()
    if confirm in ("y", "yes"):
        delete_record_by_id(records, rec["record_id"])
        print(f"Record '{rec['record_id']}' deleted successfully.")
    else:
        print("Deletion cancelled.")
