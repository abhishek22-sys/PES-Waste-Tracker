"""
other_waste.py
OtherWaste subclass inheriting from WasteRecord.
"""

from models.waste_record import WasteRecord


class OtherWaste(WasteRecord):
    """Represents miscellaneous, sanitary, or special-care waste collections."""

    def get_category(self):
        """Return the Other category label."""
        return "Other"

    def calculate_weight(self):
        """Return the recorded miscellaneous waste weight in kilograms."""
        return super().calculate_weight()

    def get_disposal_guideline(self):
        """Return other waste handling guideline."""
        return "Mixed/special handling: verify Sanitary or Special Care disposal rules."

    def display_record(self):
        """Extend base record display with other waste handling detail."""
        return f"{super().display_record()} | Note: {self.get_disposal_guideline()}"
