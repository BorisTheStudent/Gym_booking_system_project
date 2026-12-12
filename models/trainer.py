"""Trainer: a gym trainer (table trainers)."""
from dataclasses import dataclass

from database import query


@dataclass
class Trainer:
    first_name: str
    last_name: str
    specialty: str
    email: str

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @classmethod
    def all(cls):
        rows = query(
            "SELECT first_name, last_name, specialty, email FROM trainers ORDER BY last_name"
        )
        return [cls(**row) for row in rows]
