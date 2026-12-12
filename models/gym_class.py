"""GymClass: a scheduled class with its trainer (tables classes and trainers)."""
from dataclasses import dataclass
from datetime import date, timedelta

from database import query


@dataclass
class GymClass:
    class_id: int
    class_name: str
    class_date: date
    start_time: timedelta  # MySQL TIME arrives as a timedelta
    capacity: int
    trainer: str
    specialty: str
    trainer_email: str
    free_spots: int

    @property
    def is_full(self):
        return self.free_spots <= 0

    @classmethod
    def upcoming(cls):
        """Classes that have not started yet, with the number of free spots."""
        rows = query("""
            SELECT c.class_id, c.class_name, c.class_date, c.start_time, c.capacity,
                   CONCAT(t.first_name, ' ', t.last_name) AS trainer, t.specialty,
                   t.email AS trainer_email,
                   c.capacity - COUNT(b.booking_id) AS free_spots
            FROM classes c
            JOIN trainers t ON t.trainer_id = c.trainer_id
            LEFT JOIN bookings b ON b.class_id = c.class_id AND b.status <> 'cancelled'
            WHERE TIMESTAMP(c.class_date, c.start_time) > NOW()
            GROUP BY c.class_id, t.trainer_id
            ORDER BY c.class_date, c.start_time
        """)
        return [cls(**row) for row in rows]
