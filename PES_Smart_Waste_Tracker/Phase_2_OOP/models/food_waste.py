"""
food_waste.py
FoodWaste subclass inheriting from WasteRecord.
"""

from models.waste_record import WasteRecord


class FoodWaste(WasteRecord):
    """Represents biodegradable food and organic kitchen waste collections."""

    def get_category(self):
        """Return the Food category label."""
        return "Food"

    def calculate_weight(self):
        """Return the recorded food waste weight in kilograms."""
        return super().calculate_weight()

    def get_disposal_guideline(self):
        """Return food waste handling guideline."""
        return "Biodegradable organic waste: route Wet stream to composting/biogas unit."

    def display_record(self):
        """Extend base record display with food waste handling detail."""
        return f"{super().display_record()} | Note: {self.get_disposal_guideline()}"
