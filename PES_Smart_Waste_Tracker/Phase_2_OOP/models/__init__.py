"""Models package for PES Smart Waste Tracker - Phase 2."""

from models.food_waste import FoodWaste
from models.other_waste import OtherWaste
from models.paper_waste import PaperWaste
from models.plastic_waste import PlasticWaste
from models.waste_record import WasteRecord

__all__ = [
    "WasteRecord",
    "FoodWaste",
    "PaperWaste",
    "PlasticWaste",
    "OtherWaste",
]
