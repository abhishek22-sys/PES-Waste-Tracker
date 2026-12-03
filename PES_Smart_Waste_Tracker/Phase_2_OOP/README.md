# PES Smart Waste Tracker – Phase 2 (Object-Oriented Programming + SQLite)

## Overview
Phase 2 extends the PES Smart Waste Tracker into a modular **Object-Oriented Programming (OOP)** console application backed by **SQLite** persistence (`database/pes_waste_tracker.db` initialized automatically from `database/schema.sql`).

- Dates use **`DD-MM-YYYY`** format (e.g., `02-12-2026`), and monthly reports use **`MM-YYYY`** (e.g., `12-2026`).
- On fresh database creation, `WasteTrackerCLI` seeds 8 initial sample waste records (`WR001`–`WR008`) into `waste_records` for immediate exploration, while `DatabaseManager(seed_sample_records=False)` remains available for clean empty-database tests.
- Initial `campus_locations` entries (`Academic Block`, `Library`, `Cafeteria`, `Hostel`, `Parking Area`, `Administrative Block`, `Food Court`) are configurable sample examples, not verified collection points at PES University.
- Enforces SQLite foreign keys (`PRAGMA foreign_keys = ON;`) and parameterized SQL queries.

## Project Structure
- `main.py` – `WasteTrackerCLI` menu controller (Options 1–15 and 0).
- `models/`
  - `waste_record.py` – Abstract base class `WasteRecord`.
  - `food_waste.py`, `paper_waste.py`, `plastic_waste.py`, `other_waste.py` – Concrete subclasses.
- `database/`
  - `schema.sql` – SQLite schema (`campus_locations` and `waste_records`).
  - `database_manager.py` – `DatabaseManager` with connection management & parameterized SQL.
- `managers/`
  - `location_manager.py` – `LocationManager` (CRUD + safe delete check).
  - `waste_manager.py` – `WasteManager` (subclass factory + CRUD + search).
- `analytics/`
  - `waste_analyzer.py` – `WasteAnalyzer` (daily/weekly/monthly reports, comparisons, insights, comparative score).
  - `report_generator.py` – `ReportGenerator` (console formatting + TXT/CSV export to `reports/`).
- `tests/` – `unittest` suite (`test_waste_record.py`, `test_waste_manager.py`, `test_waste_analyzer.py`).

## How to Run Phase 2
```bash
cd PES_Smart_Waste_Tracker/Phase_2_OOP
python main.py
```

## How to Run Unit Tests
```bash
cd PES_Smart_Waste_Tracker/Phase_2_OOP
python -m unittest discover -s tests -v
```

## Preloaded Sample Records (DD-MM-YYYY)
Seeded automatically on fresh database initialization (`WR001`–`WR008`), spanning two weeks so daily, weekly, monthly, and week-over-week reports work immediately:
1. `WR001` | `Cafeteria` | `Food` | `18.50` kg | `24-11-2026` | `Ramesh` | `Wet`
2. `WR002` | `Library` | `Paper Waste` | `6.00` kg | `25-11-2026` | `Suresh` | `Dry`
3. `WR003` | `Hostel` | `Plastic` | `4.50` kg | `27-11-2026` | `Anita` | `Dry`
4. `WR004` | `Academic Block` | `Other` | `3.00` kg | `28-11-2026` | `Kiran` | `Sanitary`
5. `WR005` | `Cafeteria` | `Food` | `14.00` kg | `30-11-2026` | `Ramesh` | `Wet`
6. `WR006` | `Food Court` | `Plastic` | `5.50` kg | `01-12-2026` | `Priya` | `Dry`
7. `WR007` | `Administrative Block` | `Paper Waste` | `4.25` kg | `02-12-2026` | `Suresh` | `Dry`
8. `WR008` | `Hostel` | `Other` | `2.25` kg | `02-12-2026` | `Anita` | `Special Care`

---

## OOP Concepts Demonstrated

| Concept | Implemented In | Why It Is Used | Project Example |
|---|---|---|---|
| **1. Class and Object** | `WasteRecord`, `FoodWaste`, `WasteManager`, `DatabaseManager`, `WasteAnalyzer`, `ReportGenerator`, `LocationManager` | Organizes domain data and behavior into cohesive reusable blueprints and runtime instances. | `cli = WasteTrackerCLI()` creates manager, analyzer, and reporter objects. |
| **2. Constructor (`__init__`)** | `WasteRecord.__init__`, `DatabaseManager.__init__`, `WasteManager.__init__` | Guarantees every object starts in a valid, initialized state with dependencies wired. | `FoodWaste("WR001", "Cafeteria", 10.0, "2026-12-02", "Ramesh", "Wet")` validates attributes on creation. |
| **3. Instance Variables** | `WasteRecord` (`_record_id`, `_location`, `_weight`, `_collection_date`, `_collector_name`, `_segregation_stream`) | Stores per-object state independently for each collected waste record. | Changing `rec1.weight` does not affect `rec2.weight`. |
| **4. Encapsulation** | `WasteRecord` properties & `DatabaseManager._db_path` | Protects internal attributes from invalid mutations (negative/zero weight, bad dates) using `@property` setters. | `record.weight = -5` raises `ValueError("Error: Weight cannot be negative.")`. |
| **5. Inheritance** | `FoodWaste`, `PaperWaste`, `PlasticWaste`, `OtherWaste` inheriting from `WasteRecord` | Reuses shared validation, attributes, and `to_dict()` logic while specializing category behavior. | `class FoodWaste(WasteRecord):` inherits `record_id`, `location`, `weight`, and validation. |
| **6. Method Overriding** | `get_category()`, `get_disposal_guideline()`, `calculate_weight()`, `display_record()` in all 4 subclasses | Lets each waste type customize category labels, handling notes, and formatted output. | `PaperWaste.display_record()` extends `super().display_record()` with paper recycling guidance. |
| **7. Polymorphism** | `WasteManager.create_record_object()` & `WasteAnalyzer` loops | Allows callers to treat `FoodWaste`, `PaperWaste`, `PlasticWaste`, and `OtherWaste` uniformly through the `WasteRecord` interface. | `sum(rec.calculate_weight() for rec in recs)` and `rec.get_category()` work identically across all subclasses. |
| **8. Abstraction** | `WasteRecord(ABC)` with `@abstractmethod` (`get_category`, `get_disposal_guideline`) | Defines a clean contract for all waste types and prevents instantiating an incomplete generic `WasteRecord`. | Instantiating `WasteRecord(...)` directly raises `TypeError`. |
| **9. Composition** | `WasteManager` (`DatabaseManager`, `LocationManager`), `WasteAnalyzer` (`WasteManager`, `LocationManager`), `ReportGenerator` (`WasteAnalyzer`, `WasteManager`) | Models *has-a* relationships cleanly for separation of concerns instead of deep inheritance. | `WasteManager` delegates SQL persistence to `self._db` and location checks to `self._location_manager`. |
| **10. Exception Handling** | `models/waste_record.py`, `managers/`, `database/database_manager.py`, `main.py` | Prevents crashes on invalid input, duplicate IDs, FK violations, or file/DB errors and prints clear user feedback. | `try ... except ValueError` in `WasteTrackerCLI` catches invalid weights/dates/deletions gracefully. |

---

## Comparative Waste Performance Score Formula
Implemented in `WasteAnalyzer.calculate_waste_performance_score()`:
- **Weekly Trend Component (0–50 pts)**:
  - When prior week total > 0 kg: $\text{clamp}\left(25 + \frac{\text{prev} - \text{curr}}{\text{prev}} \times 25,\ 0,\ 50\right)$
  - When prior week total = 0 kg: neutral `25.00` pts (no baseline).
- **Wet + Dry Recoverable Stream Share (0–50 pts)**:
  - $\frac{\text{Wet kg} + \text{Dry kg}}{\text{Total Recorded kg}} \times 50$
- **Total Score** = Trend Component + Stream Share Component (out of 100).
> *Note: This score is strictly a relative internal tracking metric defined by the formula above, not an externally certified sustainability rating.*

---

## Phase 1 vs Phase 2 Comparison

| Aspect | Phase 1 (Procedural) | Phase 2 (OOP + SQLite) |
|---|---|---|
| **Paradigm** | Procedural functions operating on dicts and lists | Classes, inheritance, polymorphism, abstraction, encapsulation, composition |
| **Data Storage** | In-memory Python list (lost on exit) | Persistent SQLite database (`campus_locations` + `waste_records` with FK enforcement) |
| **Record Representation** | Plain Python dictionaries | `WasteRecord` subclasses (`FoodWaste`, `PaperWaste`, `PlasticWaste`, `OtherWaste`) |
| **Location Management** | View and Add campus locations | Full CRUD + safe deletion blocked when waste records reference the location |
| **Reports & Analytics** | Daily, Monday–Sunday Weekly, Category, Location, Stats | All Phase 1 reports + Monthly report, Week-over-Week % comparison, Segregation Stream analysis, Data-backed Insights, Comparative Score, TXT/CSV Export |
| **Automated Tests** | Functional verification script | Structured `unittest` suite across models, managers, database, and analytics |
