"""Booking, cancelling and listing a member's bookings."""
from database import db, query


def class_booking(member_id, class_id):
    with db() as cur:
        # Lock the class row so two people cannot take the last spot.
        cur.execute(
            "SELECT capacity FROM classes WHERE class_id = %s "
            "AND TIMESTAMP(class_date, start_time) > NOW() FOR UPDATE",
            (class_id,),
        )
        cls = cur.fetchone()
        if not cls:
            return False, "This class is not open for booking."
        cur.execute(
            "SELECT status FROM bookings WHERE member_id = %s AND class_id = %s",
            (member_id, class_id),
        )
        existing = cur.fetchone()
        if existing and existing["status"] != "cancelled":
            return False, "You have already booked this class."
        cur.execute(
            "SELECT COUNT(*) AS n FROM bookings WHERE class_id = %s AND status <> 'cancelled'",
            (class_id,),
        )
        if cur.fetchone()["n"] >= cls["capacity"]:
            return False, "The class is full."
        # Insert, or reactivate a cancelled booking.
        cur.execute(
            "INSERT INTO bookings (member_id, class_id) VALUES (%s, %s) "
            "ON DUPLICATE KEY UPDATE status = 'booked', booking_time = NOW()",
            (member_id, class_id),
        )
    return True, "Class booked."


def class_cancelling(member_id, class_id):
    with db() as cur:
        cur.execute(
            "UPDATE bookings b JOIN classes c ON c.class_id = b.class_id "
            "SET b.status = 'cancelled' "
            "WHERE b.member_id = %s AND b.class_id = %s AND b.status = 'booked' "
            "AND TIMESTAMP(c.class_date, c.start_time) > NOW()",
            (member_id, class_id),
        )
        if cur.rowcount:
            return True, "Booking cancelled."
    return False, "This booking cannot be cancelled."


def members_bookings_list(member_id):
    return query("""
        SELECT c.class_id, c.class_name, c.class_date, c.start_time, b.status,
               TIMESTAMP(c.class_date, c.start_time) > NOW() AS upcoming
        FROM bookings b
        JOIN classes c ON c.class_id = b.class_id
        WHERE b.member_id = %s
        ORDER BY c.class_date DESC, c.start_time DESC
    """, (member_id,))
