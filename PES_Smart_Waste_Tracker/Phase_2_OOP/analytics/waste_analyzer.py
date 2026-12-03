'''
waste_analyzer.py
WasteAnalyzer performs all calculations, trend comparisons, segregation analysis,
data-backed insights, and documented comparative scoring in Phase 2.
'''

from datetime import date, datetime, timedelta

from models.waste_record import WasteRecord


class WasteAnalyzer:
    """Computes analytics and trends from persisted WasteRecord objects."""

    EMPTY_RECORDS_MSG = "No waste records found. Please add a record first."

    def __init__(self, waste_manager, location_manager):
        """Initialize WasteAnalyzer using composition with managers."""
        self._waste_manager = waste_manager
        self._location_manager = location_manager

    def _get_records(self, records=None):
        """Return provided records list or fetch all records from WasteManager."""
        if records is not None:
            return records
        return self._waste_manager.view_all_records()

    def calculate_total_waste(self, records=None):
        """Calculate total weight in kg using polymorphic calculate_weight()."""
        recs = self._get_records(records)
        return round(sum(rec.calculate_weight() for rec in recs), 2)

    def calculate_average_weight(self, records=None):
        """Calculate average weight per collection in kg."""
        recs = self._get_records(records)
        if not recs:
            return 0.0
        return round(self.calculate_total_waste(recs) / len(recs), 2)

    def calculate_category_wise_waste(self, records=None):
        """
        Calculate weight, count, and share (%) per waste category,
        and identify the highest contributing category.
        """
        recs = self._get_records(records)
        categories = {
            cat: {"weight": 0.0, "count": 0, "percentage": 0.0}
            for cat in WasteRecord.VALID_CATEGORIES
        }
        if not recs:
            return {
                "categories": categories,
                "total_weight": 0.0,
                "highest_categories": [],
                "highest_weight": 0.0,
            }

        for rec in recs:
            cat = rec.get_category()
            categories[cat]["weight"] = round(
                categories[cat]["weight"] + rec.calculate_weight(), 2
            )
            categories[cat]["count"] += 1

        total = self.calculate_total_waste(recs)
        for cat in categories:
            if total > 0:
                categories[cat]["percentage"] = round(
                    (categories[cat]["weight"] / total) * 100.0, 2
                )

        max_w = max(data["weight"] for data in categories.values())
        highest = [
            cat for cat, data in categories.items() if data["weight"] == max_w and max_w > 0
        ]
        return {
            "categories": categories,
            "total_weight": total,
            "highest_categories": highest,
            "highest_weight": max_w,
        }

    def calculate_location_wise_waste(self, records=None):
        """
        Calculate total waste and collection count for each campus location.
        """
        recs = self._get_records(records)
        configured = self._location_manager.view_locations()
        totals = {
            loc["location_name"]: {"weight": 0.0, "count": 0, "percentage": 0.0}
            for loc in configured
        }

        for rec in recs:
            loc = rec.location
            if loc not in totals:
                totals[loc] = {"weight": 0.0, "count": 0, "percentage": 0.0}
            totals[loc]["weight"] = round(
                totals[loc]["weight"] + rec.calculate_weight(), 2
            )
            totals[loc]["count"] += 1

        total = self.calculate_total_waste(recs)
        if total > 0:
            for loc in totals:
                totals[loc]["percentage"] = round(
                    (totals[loc]["weight"] / total) * 100.0, 2
                )

        highest_locs, highest_weight = self.identify_highest_waste_locations(totals)
        return {
            "locations": totals,
            "total_weight": total,
            "highest_locations": highest_locs,
            "highest_weight": highest_weight,
        }

    @staticmethod
    def identify_highest_waste_locations(location_totals):
        """Return (list_of_top_location_names, max_weight) from location totals dict."""
        if not location_totals:
            return [], 0.0
        max_w = max(item["weight"] for item in location_totals.values())
        if max_w <= 0:
            return [], 0.0
        top = [loc for loc, item in location_totals.items() if item["weight"] == max_w]
        return top, max_w

    def generate_daily_report(self, target_date):
        """Generate daily waste report data for a validated DD-MM-YYYY date."""
        clean_date = WasteRecord.validate_date_value(target_date)
        recs = self._waste_manager.search_records(collection_date=clean_date)
        total = self.calculate_total_waste(recs)
        cat_summary = self.calculate_category_wise_waste(recs)
        return {
            "date": clean_date,
            "collection_count": len(recs),
            "total_weight": total,
            "records": recs,
            "categories": cat_summary["categories"],
        }

    @staticmethod
    def get_week_bounds(reference_date):
        """Return (monday_str, sunday_str) in DD-MM-YYYY for the week of `reference_date`."""
        clean_date = WasteRecord.validate_date_value(reference_date)
        dt = datetime.strptime(clean_date, "%d-%m-%Y").date()
        monday = dt - timedelta(days=dt.weekday())
        sunday = monday + timedelta(days=6)
        return monday.strftime("%d-%m-%Y"), sunday.strftime("%d-%m-%Y")

    def generate_weekly_report(self, reference_date):
        """Generate Monday-to-Sunday weekly waste report data."""
        week_start, week_end = self.get_week_bounds(reference_date)
        start_dt = datetime.strptime(week_start, "%d-%m-%Y").date()
        end_dt = datetime.strptime(week_end, "%d-%m-%Y").date()
        all_recs = self._get_records()
        weekly_recs = [
            rec
            for rec in all_recs
            if start_dt <= datetime.strptime(rec.collection_date, "%d-%m-%Y").date() <= end_dt
        ]
        cat_data = self.calculate_category_wise_waste(weekly_recs)
        cats = cat_data["categories"]
        return {
            "week_start": week_start,
            "week_end": week_end,
            "collection_count": len(weekly_recs),
            "total_weight": cat_data["total_weight"],
            "food_waste": cats["Food"]["weight"],
            "paper_waste": cats["Paper Waste"]["weight"],
            "plastic_waste": cats["Plastic"]["weight"],
            "other_waste": cats["Other"]["weight"],
            "records": weekly_recs,
        }

    def generate_monthly_report(self, month_input):
        """Generate monthly waste report data for MM-YYYY (also accepts YYYY-MM)."""
        if not month_input or not str(month_input).strip():
            raise ValueError("Error: Month cannot be empty.")
        cleaned = str(month_input).strip()
        parsed_month = None
        for fmt in ("%m-%Y", "%Y-%m"):
            try:
                parsed_month = datetime.strptime(cleaned, fmt)
                break
            except ValueError:
                continue
        if parsed_month is None:
            raise ValueError(
                "Error: Invalid month format. Please use MM-YYYY (e.g., 12-2026)."
            )

        target_mm_yyyy = parsed_month.strftime("%m-%Y")
        all_recs = self._get_records()
        monthly_recs = [
            rec for rec in all_recs if rec.collection_date.endswith(f"-{target_mm_yyyy}")
        ]
        cat_data = self.calculate_category_wise_waste(monthly_recs)
        loc_data = self.calculate_location_wise_waste(monthly_recs)
        return {
            "month": target_mm_yyyy,
            "collection_count": len(monthly_recs),
            "total_weight": cat_data["total_weight"],
            "categories": cat_data["categories"],
            "locations": loc_data["locations"],
            "highest_locations": loc_data["highest_locations"],
            "highest_location_weight": loc_data["highest_weight"],
            "records": monthly_recs,
        }

    def compare_weekly_waste(self, reference_date=None):
        """
        Compare current week (Monday-Sunday) with previous week (Monday-Sunday).
        Calculates absolute change and percentage increase or decrease.
        """
        if reference_date is None:
            ref_str = date.today().strftime("%d-%m-%Y")
        else:
            ref_str = WasteRecord.validate_date_value(reference_date)

        curr_start, curr_end = self.get_week_bounds(ref_str)
        curr_monday = datetime.strptime(curr_start, "%d-%m-%Y").date()
        prev_monday = curr_monday - timedelta(days=7)
        prev_sunday = curr_monday - timedelta(days=1)
        prev_start = prev_monday.strftime("%d-%m-%Y")
        prev_end = prev_sunday.strftime("%d-%m-%Y")

        curr_report = self.generate_weekly_report(curr_start)
        prev_report = self.generate_weekly_report(prev_start)

        curr_total = curr_report["total_weight"]
        prev_total = prev_report["total_weight"]
        difference = round(curr_total - prev_total, 2)

        if prev_total == 0:
            pct_change = None
            if curr_total == 0:
                trend_label = "No waste recorded in either week"
            else:
                trend_label = "No previous week baseline (0.00 kg recorded last week)"
        else:
            pct_change = round((difference / prev_total) * 100.0, 2)
            if difference > 0:
                trend_label = f"Increase of {abs(pct_change):.2f}%"
            elif difference < 0:
                trend_label = f"Decrease of {abs(pct_change):.2f}%"
            else:
                trend_label = "No change (0.00%)"

        return {
            "current_week_start": curr_start,
            "current_week_end": curr_end,
            "current_total": curr_total,
            "current_count": curr_report["collection_count"],
            "previous_week_start": prev_start,
            "previous_week_end": prev_end,
            "previous_total": prev_total,
            "previous_count": prev_report["collection_count"],
            "difference": difference,
            "percentage_change": pct_change,
            "trend_label": trend_label,
        }

    def analyze_segregation_streams(self, records=None):
        """Analyze recorded quantities across Wet, Dry, Sanitary, and Special Care streams."""
        recs = self._get_records(records)
        streams = {
            stream: {"weight": 0.0, "count": 0, "percentage": 0.0}
            for stream in WasteRecord.VALID_STREAMS
        }
        if not recs:
            return {"streams": streams, "total_weight": 0.0}

        for rec in recs:
            stream = rec.segregation_stream
            streams[stream]["weight"] = round(
                streams[stream]["weight"] + rec.calculate_weight(), 2
            )
            streams[stream]["count"] += 1

        total = self.calculate_total_waste(recs)
        if total > 0:
            for stream in streams:
                streams[stream]["percentage"] = round(
                    (streams[stream]["weight"] / total) * 100.0, 2
                )

        return {"streams": streams, "total_weight": total}

    def generate_waste_reduction_insights(self, records=None):
        """
        Produce simple waste insights based strictly on recorded data,
        clearly separating measured results from recommendations.
        """
        recs = self._get_records(records)
        if not recs:
            return {"measured_results": [], "recommendations": []}

        cat_data = self.calculate_category_wise_waste(recs)
        loc_data = self.calculate_location_wise_waste(recs)
        stream_data = self.analyze_segregation_streams(recs)

        measured = []
        recommendations = []

        if cat_data["highest_categories"]:
            top_cat = ", ".join(cat_data["highest_categories"])
            top_cat_w = cat_data["highest_weight"]
            top_cat_pct = cat_data["categories"][cat_data["highest_categories"][0]]["percentage"]
            measured.append(
                f"Highest recorded waste category: {top_cat} at {top_cat_w:.2f} kg "
                f"({top_cat_pct:.2f}% of total recorded waste)."
            )

            if "Food" in cat_data["highest_categories"]:
                recommendations.append(
                    "Focus on portion planning and routing Wet food waste to campus composting."
                )
            if "Plastic" in cat_data["highest_categories"]:
                recommendations.append(
                    "Promote reusable bottles/containers and place dedicated clean-plastic bins."
                )
            if "Paper Waste" in cat_data["highest_categories"]:
                recommendations.append(
                    "Encourage double-sided printing and dry paper recycling collection drives."
                )
            if "Other" in cat_data["highest_categories"]:
                recommendations.append(
                    "Audit 'Other' waste entries to see if items can be separated into recyclable streams."
                )

        if loc_data["highest_locations"]:
            top_locs = ", ".join(loc_data["highest_locations"])
            measured.append(
                f"Highest recorded campus location: {top_locs} at "
                f"{loc_data['highest_weight']:.2f} kg."
            )
            recommendations.append(
                f"Review bin capacity and collection frequency at {top_locs}."
            )

        special_w = stream_data["streams"]["Special Care"]["weight"]
        if special_w > 0:
            measured.append(
                f"Special Care stream recorded {special_w:.2f} kg "
                f"({stream_data['streams']['Special Care']['percentage']:.2f}% of total)."
            )
            recommendations.append(
                "Ensure Special Care waste is logged with clear handling checks and never mixed with Wet/Dry bins."
            )

        return {
            "measured_results": measured,
            "recommendations": recommendations,
        }

    def calculate_waste_performance_score(self, reference_date=None):
        """
        Calculate a documented comparative tracking score (0 to 100) using recorded data.

        Explicit Formula:
          1. Weekly Trend Component (0 to 50 points):
             - If previous week total > 0:
               trend_score = clamp(25 + ((prev_total - curr_total) / prev_total) * 25, 0, 50)
               (25 pts = unchanged, >25 pts = reduction vs prior week, <25 pts = increase)
             - If previous week total == 0:
               trend_score = 25.0 (neutral baseline due to missing prior-week data)
          2. Recoverable Stream Share Component (0 to 50 points):
             - share_score = ((Wet_kg + Dry_kg) / total_recorded_kg) * 50
             - Measures proportion of recorded weight classified into Wet/Dry recoverable streams
               versus Sanitary/Special Care streams.

        Note: This is an internal comparative tracking score defined solely by the formula
        above. It is not an externally validated sustainability certification.
        """
        recs = self._get_records()
        if not recs:
            return None

        comparison = self.compare_weekly_waste(reference_date=reference_date)
        prev_total = comparison["previous_total"]
        curr_total = comparison["current_total"]

        if prev_total > 0:
            raw_trend = 25.0 + ((prev_total - curr_total) / prev_total) * 25.0
            trend_score = round(max(0.0, min(50.0, raw_trend)), 2)
            trend_basis = (
                f"Compared {comparison['current_week_start']}..{comparison['current_week_end']} "
                f"({curr_total:.2f} kg) vs prior week ({prev_total:.2f} kg)"
            )
        else:
            trend_score = 25.0
            trend_basis = "Neutral 25.00/50 assigned because previous week has 0.00 kg baseline"

        stream_data = self.analyze_segregation_streams(recs)
        total_w = stream_data["total_weight"]
        wet_w = stream_data["streams"]["Wet"]["weight"]
        dry_w = stream_data["streams"]["Dry"]["weight"]
        recoverable_ratio = ((wet_w + dry_w) / total_w) if total_w > 0 else 0.0
        stream_score = round(recoverable_ratio * 50.0, 2)

        total_score = round(trend_score + stream_score, 2)
        return {
            "total_score": total_score,
            "max_score": 100.0,
            "trend_score": trend_score,
            "stream_score": stream_score,
            "trend_basis": trend_basis,
            "recoverable_share_pct": round(recoverable_ratio * 100.0, 2),
            "formula_note": (
                "Comparative Tracking Score = Weekly Trend (0-50) + Wet/Dry Stream Share (0-50). "
                "Defined for internal trend tracking only; not a certified sustainability metric."
            ),
        }
