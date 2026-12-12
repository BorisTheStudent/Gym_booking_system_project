"""Booking: a member's place in a class (table bookings)."""
from dataclasses import dataclass
from datetime import date, timedelta

from database import db, query
from errors import AppError


@dataclass
class Booking:
    member_id: int
    class_id: int
    class_name: str
    class_date: date
    start_time: timedelta
    status: str  # booked, attended or cancelled
    upcoming: bool

    @property
    def can_cancel(self):
        return self.status == "booked" and self.upcoming

    @property
    def can_remove(self):
        return self.status == "cancelled"

    # ----- Read -----
    @classmethod
    def for_member(cls, member_id):
        """All bookings of one member, newest class first."""
        rows = query("""
            SELECT c.class_id, c.class_name, c.class_date, c.start_time, b.status,
                   TIMESTAMP(c.class_date, c.start_time) > NOW() AS upcoming
            FROM bookings b
            JOIN classes c ON c.class_id = b.class_id
            WHERE b.member_id = %s
            ORDER BY c.class_date DESC, c.start_time DESC
        """, (member_id,))
        return [cls(member_id=member_id, **{**row, "upcoming": bool(row["upcoming"])}) for row in rows]

    # ----- Create -----
    @classmethod
    def create(cls, member_id, class_id):
        """Book a class. Raises AppError if it is closed, already booked or full."""
        with db() as cur:
            # Lock the class row so two people cannot take the last spot.
            cur.execute(
                "SELECT capacity FROM classes WHERE class_id = %s "
                "AND TIMESTAMP(class_date, start_time) > NOW() FOR UPDATE",
                (class_id,),
            )
            gym_class = cur.fetchone()
            if not gym_class:
                raise AppError("This class is not open for booking.")
            cur.execute(
                "SELECT status FROM bookings WHERE member_id = %s AND class_id = %s",
                (member_id, class_id),
            )
            existing = cur.fetchone()
            if existing and existing["status"] != "cancelled":
                raise AppError("You have already booked this class.")
            cur.execute(
                "SELECT COUNT(*) AS n FROM bookings WHERE class_id = %s AND status <> 'cancelled'",
                (class_id,),
            )
            if cur.fetchone()["n"] >= gym_class["capacity"]:
                raise AppError("The class is full.")
            # Insert, or reactivate a cancelled booking.
            cur.execute(
                "INSERT INTO bookings (member_id, class_id) VALUES (%s, %s) "
                "ON DUPLICATE KEY UPDATE status = 'booked', booking_time = NOW()",
                (member_id, class_id),
            )

    # ----- Update -----
    @classmethod
    def cancel(cls, member_id, class_id):
        """Mark an upcoming booking as cancelled."""
        with db() as cur:
            cur.execute(
                "UPDATE bookings b JOIN classes c ON c.class_id = b.class_id "
                "SET b.status = 'cancelled' "
                "WHERE b.member_id = %s AND b.class_id = %s AND b.status = 'booked' "
                "AND TIMESTAMP(c.class_date, c.start_time) > NOW()",
                (member_id, class_id),
            )
            if not cur.rowcount:
                raise AppError("This booking cannot be cancelled.")

    # ----- Delete -----
    @classmethod
    def remove(cls, member_id, class_id):
        """Delete a cancelled booking from the list for good."""
        with db() as cur:
            cur.execute(
                "DELETE FROM bookings "
                "WHERE member_id = %s AND class_id = %s AND status = 'cancelled'",
                (member_id, class_id),
            )
            if not cur.rowcount:
                raise AppError("Only cancelled bookings can be removed.")
