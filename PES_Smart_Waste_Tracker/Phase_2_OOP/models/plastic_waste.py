"""
plastic_waste.py
PlasticWaste subclass inheriting from WasteRecord.
"""

from models.waste_record import WasteRecord


class PlasticWaste(WasteRecord):
    """Represents plastic packaging, bottles, and polymer waste collections."""

    def get_category(self):
        """Return the Plastic category label."""
        return "Plastic"

    def calculate_weight(self):
        """Return the recorded plastic waste weight in kilograms."""
        return super().calculate_weight()

    def get_disposal_guideline(self):
        """Return plastic waste handling guideline."""
        return "Polymer recyclable: sort clean dry plastics for authorized recycling."

    def display_record(self):
        """Extend base record display with plastic waste handling detail."""
        return f"{super().display_record()} | Note: {self.get_disposal_guideline()}"
