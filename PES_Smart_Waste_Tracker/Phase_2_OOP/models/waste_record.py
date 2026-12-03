"""
waste_record.py
Abstract base class WasteRecord demonstrating Abstraction, Encapsulation,
Constructors, Instance Variables, and Validation in Phase 2.
"""

from abc import ABC, abstractmethod
from datetime import datetime
import math


class WasteRecord(ABC):
    """Abstract base class representing a single campus waste collection record."""

    VALID_CATEGORIES = ("Food", "Paper Waste", "Plastic", "Other")
    VALID_STREAMS = ("Wet", "Dry", "Sanitary", "Special Care")

    def __init__(
        self,
        record_id,
        location,
        weight,
        collection_date,
        collector_name,
        segregation_stream,
    ):
        """Initialize and validate encapsulated waste record attributes."""
        self.record_id = record_id
        self.location = location
        self.weight = weight
        self.collection_date = collection_date
        self.collector_name = collector_name
        self.segregation_stream = segregation_stream

    @property
    def record_id(self):
        return self._record_id

    @record_id.setter
    def record_id(self, value):
        if not value or not str(value).strip():
            raise ValueError("Error: Record ID cannot be empty.")
        self._record_id = str(value).strip().upper()

    @property
    def location(self):
        return self._location

    @location.setter
    def location(self, value):
        if not value or not str(value).strip():
            raise ValueError("Error: Campus location cannot be empty.")
        self._location = " ".join(str(value).strip().split())

    @property
    def weight(self):
        return self._weight

    @weight.setter
    def weight(self, value):
        self._weight = self.validate_weight_value(value)

    @property
    def collection_date(self):
        return self._collection_date

    @collection_date.setter
    def collection_date(self, value):
        self._collection_date = self.validate_date_value(value)

    @property
    def collector_name(self):
        return self._collector_name

    @collector_name.setter
    def collector_name(self, value):
        if not value or not str(value).strip():
            raise ValueError("Error: Collector name cannot be empty.")
        cleaned = " ".join(str(value).strip().split())
        if not any(ch.isalpha() for ch in cleaned):
            raise ValueError("Error: Collector name must contain letters.")
        self._collector_name = cleaned

    @property
    def segregation_stream(self):
        return self._segregation_stream

    @segregation_stream.setter
    def segregation_stream(self, value):
        matched = self.match_segregation_stream(value)
        if matched is None:
            raise ValueError(
                f"Error: Invalid segregation stream '{value}'. "
                f"Valid streams: {', '.join(self.VALID_STREAMS)}."
            )
        self._segregation_stream = matched

    @staticmethod
    def validate_weight_value(value):
        """Validate that weight is a positive finite float."""
        try:
            numeric = float(str(value).strip())
        except (ValueError, TypeError) as exc:
            raise ValueError("Error: Weight must be a valid number.") from exc

        if math.isnan(numeric) or math.isinf(numeric):
            raise ValueError("Error: Weight must be a finite number.")
        if numeric < 0:
            raise ValueError("Error: Weight cannot be negative.")
        if numeric == 0:
            raise ValueError("Error: Weight cannot be zero. Enter a positive value in kg.")
        return round(numeric, 2)

    @staticmethod
    def validate_date_value(value):
        """Validate that collection_date matches DD-MM-YYYY."""
        if not value or not str(value).strip():
            raise ValueError("Error: Collection date cannot be empty.")
        cleaned = str(value).strip()
        try:
            parsed = datetime.strptime(cleaned, "%d-%m-%Y")
            return parsed.strftime("%d-%m-%Y")
        except ValueError as exc:
            raise ValueError(
                "Error: Invalid date. Please use DD-MM-YYYY format (e.g., 02-12-2026)."
            ) from exc

    @classmethod
    def match_segregation_stream(cls, value):
        """Match segregation stream by number (1-4) or name (case-insensitive)."""
        if not value or not str(value).strip():
            return None
        cleaned = str(value).strip()
        if cleaned.isdigit():
            idx = int(cleaned)
            if 1 <= idx <= len(cls.VALID_STREAMS):
                return cls.VALID_STREAMS[idx - 1]
            return None
        for stream in cls.VALID_STREAMS:
            if stream.lower() == cleaned.lower():
                return stream
        return None

    @classmethod
    def match_category(cls, value):
        """Match waste category by number (1-4) or name (case-insensitive)."""
        if not value or not str(value).strip():
            return None
        cleaned = str(value).strip()
        if cleaned.isdigit():
            idx = int(cleaned)
            if 1 <= idx <= len(cls.VALID_CATEGORIES):
                return cls.VALID_CATEGORIES[idx - 1]
            return None
        for cat in cls.VALID_CATEGORIES:
            if cat.lower() == cleaned.lower():
                return cat
        return None

    def validate_record(self):
        """Validate all encapsulated attributes of the record and return True if valid."""
        self.record_id = self._record_id
        self.location = self._location
        self.weight = self._weight
        self.collection_date = self._collection_date
        self.collector_name = self._collector_name
        self.segregation_stream = self._segregation_stream
        return True

    def calculate_weight(self):
        """Return the validated weight in kilograms (overridable by subclasses)."""
        return round(self._weight, 2)

    @abstractmethod
    def get_category(self):
        """Return the waste category name implemented by each subclass."""

    @abstractmethod
    def get_disposal_guideline(self):
        """Return category-specific handling and reporting guidance."""

    def display_record(self):
        """Return a formatted representation of the waste record."""
        return (
            f"[{self._record_id}] Date: {self._collection_date} | "
            f"Location: {self._location} | Category: {self.get_category()} | "
            f"Weight: {self.calculate_weight():.2f} kg | "
            f"Stream: {self._segregation_stream} | Collector: {self._collector_name}"
        )

    def to_dict(self):
        """Convert the record object into a plain dictionary."""
        return {
            "record_id": self._record_id,
            "location": self._location,
            "category": self.get_category(),
            "weight": self.calculate_weight(),
            "collection_date": self._collection_date,
            "collector_name": self._collector_name,
            "segregation_stream": self._segregation_stream,
        }
