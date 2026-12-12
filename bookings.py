"""Booking, cancelling, removing and listing a member's bookings."""
from errors import as_result
from models import Booking


def class_booking(member_id, class_id):
    """Returns (ok, message)."""
    return as_result(lambda: Booking.create(member_id, class_id), "Class booked.")


def class_cancelling(member_id, class_id):
    """Returns (ok, message)."""
    return as_result(lambda: Booking.cancel(member_id, class_id), "Booking cancelled.")


def booking_removing(member_id, class_id):
    """Delete a cancelled booking. Returns (ok, message)."""
    return as_result(lambda: Booking.remove(member_id, class_id), "Booking removed.")


def members_bookings_list(member_id):
    return Booking.for_member(member_id)
