'''
report_generator.py
ReportGenerator formats structured text/CSV reports from WasteAnalyzer results
and exports them to the Phase_2_OOP/reports/ directory.
'''

import csv
from datetime import datetime
import os


DEFAULT_REPORTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "reports"
)


class ReportGenerator:
    """Formats analytical summaries into readable reports and exports them to disk."""

    def __init__(self, analyzer, waste_manager, reports_dir=None):
        """Initialize ReportGenerator using composition."""
        self._analyzer = analyzer
        self._waste_manager = waste_manager
        self._reports_dir = reports_dir or DEFAULT_REPORTS_DIR

    @property
    def reports_dir(self):
        return self._reports_dir

    @staticmethod
    def format_records_table(records):
        """Format a list of WasteRecord subclass objects into an ASCII table."""
        if not records:
            return WasteAnalyzer_empty_msg()

        header = (
            f"{'ID':<8} | {'Location':<21} | {'Category':<12} | "
            f"{'Weight(kg)':>10} | {'Date':<10} | {'Collector':<16} | {'Stream':<12}"
        )
        sep = "-" * len(header)
        lines = [sep, header, sep]
        for rec in records:
            lines.append(
                f"{rec.record_id:<8} | {rec.location:<21} | {rec.get_category():<12} | "
                f"{rec.calculate_weight():>10.2f} | {rec.collection_date:<10} | "
                f"{rec.collector_name:<16} | {rec.segregation_stream:<12}"
            )
        lines.append(sep)
        return "\n".join(lines)

    def format_daily_report(self, target_date):
        """Build formatted Daily Waste Report text."""
        data = self._analyzer.generate_daily_report(target_date)
        lines = [
            "=== DAILY WASTE REPORT ===",
            f"Date                  : {data['date']}",
            f"Total Collections     : {data['collection_count']}",
            f"Total Waste Collected : {data['total_weight']:.2f} kg",
            "",
            "Category Breakdown:",
        ]
        for cat, info in data["categories"].items():
            lines.append(f"  - {cat:<12}: {info['weight']:.2f} kg ({info['count']} record(s))")
        if data["records"]:
            lines.append("")
            lines.append(self.format_records_table(data["records"]))
        else:
            lines.append(f"\nNo waste collections recorded on {data['date']}.")
        return "\n".join(lines)

    def format_weekly_report(self, reference_date):
        """Build formatted Monday-to-Sunday Weekly Waste Report text."""
        data = self._analyzer.generate_weekly_report(reference_date)
        lines = [
            "=== WEEKLY WASTE REPORT (MONDAY TO SUNDAY) ===",
            f"Week Period           : {data['week_start']} (Mon) to {data['week_end']} (Sun)",
            f"Number of Collections : {data['collection_count']}",
            f"Total Waste           : {data['total_weight']:.2f} kg",
            f"  - Food Waste        : {data['food_waste']:.2f} kg",
            f"  - Paper Waste       : {data['paper_waste']:.2f} kg",
            f"  - Plastic Waste     : {data['plastic_waste']:.2f} kg",
            f"  - Other Waste       : {data['other_waste']:.2f} kg",
        ]
        if data["records"]:
            lines.append("")
            lines.append(self.format_records_table(data["records"]))
        return "\n".join(lines)

    def format_monthly_report(self, year_month):
        """Build formatted Monthly Waste Report text."""
        data = self._analyzer.generate_monthly_report(year_month)
        lines = [
            "=== MONTHLY WASTE REPORT ===",
            f"Month                 : {data['month']}",
            f"Number of Collections : {data['collection_count']}",
            f"Total Waste           : {data['total_weight']:.2f} kg",
            "",
            "Category Breakdown:",
        ]
        for cat, info in data["categories"].items():
            lines.append(
                f"  - {cat:<12}: {info['weight']:.2f} kg "
                f"({info['percentage']:.2f}%, {info['count']} record(s))"
            )
        if data["highest_locations"]:
            lines.append(
                f"\nHighest Waste Location(s): {', '.join(data['highest_locations'])} "
                f"({data['highest_location_weight']:.2f} kg)"
            )
        if data["records"]:
            lines.append("")
            lines.append(self.format_records_table(data["records"]))
        else:
            lines.append(f"\nNo waste collections recorded in {data['month']}.")
        return "\n".join(lines)

    def format_category_report(self):
        """Build formatted Category-wise Analysis report text."""
        recs = self._waste_manager.view_all_records()
        if not recs:
            return self._analyzer.EMPTY_RECORDS_MSG

        data = self._analyzer.calculate_category_wise_waste(recs)
        lines = [
            "=== CATEGORY-WISE WASTE ANALYSIS ===",
            f"{'Category':<15} | {'Collections':>11} | {'Weight(kg)':>12} | {'Share(%)':>8}",
            "-" * 55,
        ]
        for cat, info in data["categories"].items():
            lines.append(
                f"{cat:<15} | {info['count']:>11} | {info['weight']:>12.2f} | {info['percentage']:>7.2f}%"
            )
        lines.append("-" * 55)
        lines.append(
            f"{'Total':<15} | {len(recs):>11} | {data['total_weight']:>12.2f} | {100.00:>7.2f}%"
        )
        if data["highest_categories"]:
            lines.append(
                f"\nHighest Contributing Category: {', '.join(data['highest_categories'])} "
                f"({data['highest_weight']:.2f} kg)"
            )
        return "\n".join(lines)

    def format_location_report(self):
        """Build formatted Location-wise Analysis report text."""
        recs = self._waste_manager.view_all_records()
        if not recs:
            return self._analyzer.EMPTY_RECORDS_MSG

        data = self._analyzer.calculate_location_wise_waste(recs)
        lines = [
            "=== LOCATION-WISE WASTE ANALYSIS ===",
            f"{'Campus Location':<24} | {'Collections':>11} | {'Weight(kg)':>12} | {'Share(%)':>8}",
            "-" * 64,
        ]
        for loc, info in data["locations"].items():
            lines.append(
                f"{loc:<24} | {info['count']:>11} | {info['weight']:>12.2f} | {info['percentage']:>7.2f}%"
            )
        lines.append("-" * 64)
        if data["highest_locations"]:
            lines.append(
                f"\nHighest Waste-Generating Location: {', '.join(data['highest_locations'])} "
                f"({data['highest_weight']:.2f} kg)"
            )
        return "\n".join(lines)

    def format_statistics_report(self, reference_date=None):
        """Build overall Waste Collection Statistics, Insights, and Comparative Score."""
        recs = self._waste_manager.view_all_records()
        if not recs:
            return self._analyzer.EMPTY_RECORDS_MSG

        total_w = self._analyzer.calculate_total_waste(recs)
        avg_w = self._analyzer.calculate_average_weight(recs)
        cat_data = self._analyzer.calculate_category_wise_waste(recs)
        loc_data = self._analyzer.calculate_location_wise_waste(recs)
        insights = self._analyzer.generate_waste_reduction_insights(recs)
        score = self._analyzer.calculate_waste_performance_score(reference_date=reference_date)

        top_locs = ", ".join(loc_data["highest_locations"]) or "N/A"
        top_cats = ", ".join(cat_data["highest_categories"]) or "N/A"

        lines = [
            "=== WASTE COLLECTION STATISTICS ===",
            f"Total Waste Collected         : {total_w:.2f} kg",
            f"Total Number of Records       : {len(recs)}",
            f"Average Weight per Collection : {avg_w:.2f} kg",
            f"Highest Waste Location(s)     : {top_locs} ({loc_data['highest_weight']:.2f} kg)",
            f"Most Collected Category       : {top_cats} ({cat_data['highest_weight']:.2f} kg)",
            "",
            "--- Measured Observations (From Recorded Data) ---",
        ]
        for item in insights["measured_results"]:
            lines.append(f"  * {item}")

        lines.append("")
        lines.append("--- Suggested Actions (Recommendations) ---")
        for rec_item in insights["recommendations"]:
            lines.append(f"  * {rec_item}")

        if score is not None:
            lines.extend(
                [
                    "",
                    "--- Comparative Waste Performance Score ---",
                    f"Score              : {score['total_score']:.2f} / {score['max_score']:.0f}",
                    f"  - Weekly Trend   : {score['trend_score']:.2f} / 50 ({score['trend_basis']})",
                    f"  - Wet+Dry Share  : {score['stream_score']:.2f} / 50 ({score['recoverable_share_pct']:.2f}% Wet+Dry)",
                    f"Formula Note       : {score['formula_note']}",
                ]
            )
        return "\n".join(lines)

    def format_weekly_comparison_report(self, reference_date=None):
        """Build formatted Current vs Previous Week comparison report."""
        recs = self._waste_manager.view_all_records()
        if not recs:
            return self._analyzer.EMPTY_RECORDS_MSG

        comp = self._analyzer.compare_weekly_waste(reference_date=reference_date)
        lines = [
            "=== WEEKLY WASTE COMPARISON (CURRENT VS PREVIOUS WEEK) ===",
            f"Current Week   : {comp['current_week_start']} to {comp['current_week_end']}",
            f"  Collections  : {comp['current_count']}",
            f"  Total Waste  : {comp['current_total']:.2f} kg",
            f"Previous Week  : {comp['previous_week_start']} to {comp['previous_week_end']}",
            f"  Collections  : {comp['previous_count']}",
            f"  Total Waste  : {comp['previous_total']:.2f} kg",
            f"Difference     : {comp['difference']:+.2f} kg",
            f"Trend          : {comp['trend_label']}",
        ]
        return "\n".join(lines)

    def format_segregation_report(self):
        """Build formatted Segregation Stream Analysis report."""
        recs = self._waste_manager.view_all_records()
        if not recs:
            return self._analyzer.EMPTY_RECORDS_MSG

        data = self._analyzer.analyze_segregation_streams(recs)
        lines = [
            "=== SEGREGATION STREAM ANALYSIS ===",
            f"{'Stream':<15} | {'Collections':>11} | {'Weight(kg)':>12} | {'Share(%)':>8}",
            "-" * 55,
        ]
        for stream, info in data["streams"].items():
            lines.append(
                f"{stream:<15} | {info['count']:>11} | {info['weight']:>12.2f} | {info['percentage']:>7.2f}%"
            )
        lines.append("-" * 55)
        lines.append(
            f"{'Total':<15} | {len(recs):>11} | {data['total_weight']:>12.2f} | {100.00:>7.2f}%"
        )
        return "\n".join(lines)

    def export_text_report(self, report_name, content):
        """Export a formatted text report to a .txt file in the reports directory."""
        os.makedirs(self._reports_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(
            ch if ch.isalnum() or ch in ("_", "-") else "_" for ch in report_name.lower()
        )
        file_path = os.path.join(self._reports_dir, f"{safe_name}_{timestamp}.txt")
        with open(file_path, "w", encoding="utf-8") as report_file:
            report_file.write(content + "\n")
        return file_path

    def export_records_csv(self, records):
        """Export waste records to a .csv file in the reports directory."""
        if not records:
            raise ValueError(self._analyzer.EMPTY_RECORDS_MSG)
        os.makedirs(self._reports_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = os.path.join(self._reports_dir, f"waste_records_{timestamp}.csv")
        fieldnames = [
            "record_id",
            "location",
            "category",
            "weight",
            "collection_date",
            "collector_name",
            "segregation_stream",
        ]
        with open(file_path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            for rec in records:
                writer.writerow(rec.to_dict())
        return file_path


def WasteAnalyzer_empty_msg():
    """Helper returning the standard empty records message."""
    return "No waste records found. Please add a record first."
