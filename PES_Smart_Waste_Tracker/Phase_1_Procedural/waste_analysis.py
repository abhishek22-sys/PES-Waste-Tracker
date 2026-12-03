"""
waste_analysis.py
Procedural module for daily, weekly, category-wise, location-wise analysis,
and overall collection statistics in Phase 1.
"""

from datetime import datetime, timedelta

from waste_operations import (
    EMPTY_RECORDS_MSG,
    WASTE_CATEGORIES,
    display_records_table,
    prompt_date,
    validate_date,
)


def calculate_daily_summary(records, target_date):
    """
    Calculate total waste collected on a specific DD-MM-YYYY date.
    Returns a summary dictionary.
    """
    valid, clean_date = validate_date(target_date)
    if not valid:
        raise ValueError(clean_date)

    matching = [rec for rec in records if rec["collection_date"] == clean_date]
    total_weight = round(sum(rec["weight"] for rec in matching), 2)
    return {
        "date": clean_date,
        "total_weight": total_weight,
        "count": len(matching),
        "records": matching,
    }


def daily_waste_summary(records):
    """Interactive prompt and display for Daily Waste Summary."""
    print("\n--- Daily Waste Summary ---")
    if not records:
        print(EMPTY_RECORDS_MSG)
        return

    target_date = prompt_date("Enter date for daily summary (DD-MM-YYYY): ")
    summary = calculate_daily_summary(records, target_date)

    print(f"\nDate             : {summary['date']}")
    print(f"Total Records    : {summary['count']}")
    print(f"Total Waste (kg) : {summary['total_weight']:.2f} kg")
    if summary["records"]:
        display_records_table(summary["records"])
    else:
        print(f"No waste collections recorded on {summary['date']}.")


def get_week_bounds(reference_date_str):
    """
    Given any date in DD-MM-YYYY format, return the Monday-to-Sunday bounds
    as (monday_str, sunday_str) in DD-MM-YYYY format.
    """
    valid, clean_date = validate_date(reference_date_str)
    if not valid:
        raise ValueError(clean_date)

    ref_date = datetime.strptime(clean_date, "%d-%m-%Y").date()
    monday = ref_date - timedelta(days=ref_date.weekday())
    sunday = monday + timedelta(days=6)
    return monday.strftime("%d-%m-%Y"), sunday.strftime("%d-%m-%Y")


def calculate_weekly_summary(records, reference_date_str):
    """
    Generate a Monday-to-Sunday weekly waste summary for the week containing
    `reference_date_str`.
    """
    week_start, week_end = get_week_bounds(reference_date_str)
    start_dt = datetime.strptime(week_start, "%d-%m-%Y").date()
    end_dt = datetime.strptime(week_end, "%d-%m-%Y").date()
    weekly_records = [
        rec
        for rec in records
        if start_dt <= datetime.strptime(rec["collection_date"], "%d-%m-%Y").date() <= end_dt
    ]

    category_totals = {cat: 0.0 for cat in WASTE_CATEGORIES}
    for rec in weekly_records:
        category_totals[rec["category"]] = round(
            category_totals.get(rec["category"], 0.0) + rec["weight"], 2
        )

    total_waste = round(sum(rec["weight"] for rec in weekly_records), 2)
    return {
        "week_start": week_start,
        "week_end": week_end,
        "total_waste": total_waste,
        "food_waste": category_totals["Food"],
        "paper_waste": category_totals["Paper Waste"],
        "plastic_waste": category_totals["Plastic"],
        "other_waste": category_totals["Other"],
        "collection_count": len(weekly_records),
    }


def weekly_waste_summary(records):
    """Interactive prompt and display for Monday-to-Sunday Weekly Waste Summary."""
    print("\n--- Weekly Waste Summary (Monday to Sunday) ---")
    if not records:
        print(EMPTY_RECORDS_MSG)
        return

    ref_date = prompt_date("Enter any date in the target week (DD-MM-YYYY): ")
    summary = calculate_weekly_summary(records, ref_date)

    print(f"\nWeek Period           : {summary['week_start']} (Mon) to {summary['week_end']} (Sun)")
    print(f"Number of Collections : {summary['collection_count']}")
    print(f"Total Waste           : {summary['total_waste']:.2f} kg")
    print(f"  - Food Waste        : {summary['food_waste']:.2f} kg")
    print(f"  - Paper Waste       : {summary['paper_waste']:.2f} kg")
    print(f"  - Plastic Waste     : {summary['plastic_waste']:.2f} kg")
    print(f"  - Other Waste       : {summary['other_waste']:.2f} kg")


def calculate_category_analysis(records):
    """
    Calculate total weight and collection count for each waste category.
    Returns a dict keyed by category name.
    """
    analysis = {cat: {"weight": 0.0, "count": 0} for cat in WASTE_CATEGORIES}
    for rec in records:
        cat = rec["category"]
        analysis[cat]["weight"] = round(analysis[cat]["weight"] + rec["weight"], 2)
        analysis[cat]["count"] += 1
    return analysis


def category_wise_analysis(records):
    """Display category-wise waste totals and percentages."""
    print("\n--- Category-wise Waste Analysis ---")
    if not records:
        print(EMPTY_RECORDS_MSG)
        return

    analysis = calculate_category_analysis(records)
    grand_total = round(sum(item["weight"] for item in analysis.values()), 2)

    print(f"\n{'Category':<15} | {'Collections':>11} | {'Total Weight(kg)':>16} | {'Share(%)':>8}")
    print("-" * 59)
    for cat in WASTE_CATEGORIES:
        weight = analysis[cat]["weight"]
        count = analysis[cat]["count"]
        pct = (weight / grand_total * 100.0) if grand_total > 0 else 0.0
        print(f"{cat:<15} | {count:>11} | {weight:>16.2f} | {pct:>7.2f}%")
    print("-" * 59)
    print(f"{'Total':<15} | {len(records):>11} | {grand_total:>16.2f} | {100.00:>7.2f}%")


def calculate_location_analysis(records, locations):
    """
    Calculate waste quantity per campus location and identify highest waste location(s).
    Returns a dictionary with `totals`, `highest_locations`, and `highest_weight`.
    """
    totals = {loc: {"weight": 0.0, "count": 0} for loc in locations}
    for rec in records:
        loc = rec["location"]
        if loc not in totals:
            totals[loc] = {"weight": 0.0, "count": 0}
        totals[loc]["weight"] = round(totals[loc]["weight"] + rec["weight"], 2)
        totals[loc]["count"] += 1

    if not records:
        return {"totals": totals, "highest_locations": [], "highest_weight": 0.0}

    max_weight = max(item["weight"] for item in totals.values())
    highest = [loc for loc, item in totals.items() if item["weight"] == max_weight and max_weight > 0]
    return {
        "totals": totals,
        "highest_locations": highest,
        "highest_weight": max_weight,
    }


def location_wise_analysis(records, locations):
    """Display location-wise waste totals and highlight the highest waste location."""
    print("\n--- Location-wise Waste Analysis ---")
    if not records:
        print(EMPTY_RECORDS_MSG)
        return

    result = calculate_location_analysis(records, locations)
    totals = result["totals"]

    print(f"\n{'Campus Location':<24} | {'Collections':>11} | {'Total Weight(kg)':>16}")
    print("-" * 58)
    for loc, data in totals.items():
        print(f"{loc:<24} | {data['count']:>11} | {data['weight']:>16.2f}")
    print("-" * 58)

    if result["highest_locations"]:
        names = ", ".join(result["highest_locations"])
        print(
            f"Highest Waste-Generating Location: {names} "
            f"({result['highest_weight']:.2f} kg)"
        )


def calculate_statistics(records):
    """
    Compute overall waste collection statistics from recorded entries.
    Returns a dict of summary metrics.
    """
    if not records:
        return None

    total_waste = round(sum(rec["weight"] for rec in records), 2)
    total_records = len(records)
    average_weight = round(total_waste / total_records, 2)

    loc_totals = {}
    cat_totals = {}
    for rec in records:
        loc = rec["location"]
        cat = rec["category"]
        loc_totals[loc] = round(loc_totals.get(loc, 0.0) + rec["weight"], 2)
        cat_totals[cat] = round(cat_totals.get(cat, 0.0) + rec["weight"], 2)

    max_loc_weight = max(loc_totals.values())
    top_locations = [loc for loc, w in loc_totals.items() if w == max_loc_weight]

    max_cat_weight = max(cat_totals.values())
    top_categories = [cat for cat, w in cat_totals.items() if w == max_cat_weight]

    return {
        "total_waste": total_waste,
        "total_records": total_records,
        "average_weight": average_weight,
        "highest_locations": top_locations,
        "highest_location_weight": max_loc_weight,
        "most_collected_categories": top_categories,
        "most_collected_category_weight": max_cat_weight,
    }


def waste_collection_statistics(records):
    """Display overall waste collection statistics."""
    print("\n--- Waste Collection Statistics ---")
    if not records:
        print(EMPTY_RECORDS_MSG)
        return

    stats = calculate_statistics(records)
    top_locs = ", ".join(stats["highest_locations"])
    top_cats = ", ".join(stats["most_collected_categories"])

    print(f"Total Waste Collected          : {stats['total_waste']:.2f} kg")
    print(f"Total Number of Records        : {stats['total_records']}")
    print(f"Average Weight per Collection  : {stats['average_weight']:.2f} kg")
    print(
        f"Highest Waste-Generating Loc.  : {top_locs} "
        f"({stats['highest_location_weight']:.2f} kg)"
    )
    print(
        f"Most Collected Waste Category  : {top_cats} "
        f"({stats['most_collected_category_weight']:.2f} kg)"
    )
