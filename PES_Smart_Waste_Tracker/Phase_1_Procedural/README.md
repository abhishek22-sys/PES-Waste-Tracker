# PES Smart Waste Tracker – Phase 1 (Procedural Programming)

## Overview
Phase 1 is a menu-driven Python 3 console application demonstrating **procedural programming** concepts (functions, lists, dictionaries, loops, conditional statements, and exception handling) to monitor and analyze campus waste collection at PES University.

- **Preloaded sample waste records** (`WR001`–`WR008`, using `DD-MM-YYYY` dates) are included on startup so reports and summaries can be explored immediately, and users can add, search, update, or delete records via the menu.
- **Configurable sample campus locations** (`Academic Block`, `Library`, `Cafeteria`, `Hostel`, `Parking Area`, `Administrative Block`, `Food Court`) are provided as initial examples and can be viewed or expanded via Menu Option `11`.

## Folder Contents
- `main.py` – Entry point and 11-option menu loop.
- `location_operations.py` – Functions for viewing, validating, selecting, and adding campus locations.
- `waste_operations.py` – Functions for record ID generation, input validation, and CRUD operations.
- `waste_analysis.py` – Functions for daily, Monday-to-Sunday weekly, category-wise, location-wise, and statistical summaries.

## How to Run Phase 1
```bash
cd PES_Smart_Waste_Tracker/Phase_1_Procedural
python main.py
```

## Preloaded Sample Records (DD-MM-YYYY)
The application starts with 8 sample records (`WR001`–`WR008`), and new records use `DD-MM-YYYY` format (e.g., `02-12-2026`):
1. `WR001` | `Cafeteria` | `Food` | `18.50` kg | `24-11-2026` | `Ramesh` | `Wet`
2. `WR002` | `Library` | `Paper Waste` | `6.00` kg | `25-11-2026` | `Suresh` | `Dry`
3. `WR003` | `Hostel` | `Plastic` | `4.50` kg | `27-11-2026` | `Anita` | `Dry`
4. `WR004` | `Academic Block` | `Other` | `3.00` kg | `28-11-2026` | `Kiran` | `Sanitary`
5. `WR005` | `Cafeteria` | `Food` | `14.00` kg | `30-11-2026` | `Ramesh` | `Wet`
6. `WR006` | `Food Court` | `Plastic` | `5.50` kg | `01-12-2026` | `Priya` | `Dry`
7. `WR007` | `Administrative Block` | `Paper Waste` | `4.25` kg | `02-12-2026` | `Suresh` | `Dry`
8. `WR008` | `Hostel` | `Other` | `2.25` kg | `02-12-2026` | `Anita` | `Special Care`

## Sample Terminal Output
```text
========== PES SMART WASTE TRACKER – PHASE 1 ==========

1. Add New Waste Record
2. View All Waste Records
3. Search Waste Records
4. Update Waste Record
5. Delete Waste Record
6. Daily Waste Summary
7. Weekly Waste Summary
8. Category-wise Analysis
9. Location-wise Analysis
10. Waste Collection Statistics
11. Manage Campus Locations
0. Exit

=======================================================
Enter your choice (0-11): 1
...
Waste record added successfully!
Generated Record ID: WR001

--- Waste Collection Statistics ---
Total Waste Collected          : 24.00 kg
Total Number of Records        : 3
Average Weight per Collection  : 8.00 kg
Highest Waste-Generating Loc.  : Cafeteria (12.50 kg)
Most Collected Waste Category  : Food (12.50 kg)
```
