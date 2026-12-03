"""
paper_waste.py
PaperWaste subclass inheriting from WasteRecord.
"""

from models.waste_record import WasteRecord


class PaperWaste(WasteRecord):
    """Represents paper, cardboard, and stationery waste collections."""

    def get_category(self):
        """Return the Paper Waste category label."""
        return "Paper Waste"

    def calculate_weight(self):
        """Return the recorded paper waste weight in kilograms."""
        return super().calculate_weight()

    def get_disposal_guideline(self):
        """Return paper waste handling guideline."""
        return "Cellulose recyclable: keep dry and uncontaminated for paper pulping."

    def display_record(self):
        """Extend base record display with paper waste handling detail."""
        return f"{super().display_record()} | Note: {self.get_disposal_guideline()}"
