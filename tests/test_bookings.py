import unittest
from datetime import date, timedelta
from unittest.mock import patch

from bookings import booking_removing, class_booking, class_cancelling
from errors import AppError
from models import Booking
from tests.helpers import FakeCursor, fake_db


def create_with(cursor):
    with patch("models.booking.db", fake_db(cursor)):
        Booking.create(member_id=1, class_id=5)


class BookingCreateTests(unittest.TestCase):
    def test_class_that_is_not_open_cannot_be_booked(self):
        with self.assertRaisesRegex(AppError, "not open"):
            create_with(FakeCursor(one=[None]))

    def test_cannot_book_the_same_class_twice(self):
        with self.assertRaisesRegex(AppError, "already booked"):
            create_with(FakeCursor(one=[{"capacity": 5}, {"status": "booked"}]))

    def test_attended_class_cannot_be_booked_again(self):
        with self.assertRaisesRegex(AppError, "already booked"):
            create_with(FakeCursor(one=[{"capacity": 5}, {"status": "attended"}]))

    def test_full_class_cannot_be_booked(self):
        with self.assertRaisesRegex(AppError, "full"):
            create_with(FakeCursor(one=[{"capacity": 2}, None, {"n": 2}]))

    def test_free_spot_is_booked(self):
        cursor = FakeCursor(one=[{"capacity": 2}, None, {"n": 1}])
        create_with(cursor)
        sql, params = cursor.executed[-1]
        self.assertTrue(sql.startswith("INSERT INTO bookings"))
        self.assertEqual(params, (1, 5))

    def test_cancelled_booking_can_be_booked_again(self):
        cursor = FakeCursor(one=[{"capacity": 2}, {"status": "cancelled"}, {"n": 0}])
        create_with(cursor)
        self.assertTrue(cursor.executed[-1][0].startswith("INSERT INTO bookings"))


class BookingCancelAndRemoveTests(unittest.TestCase):
    def test_cancel_works_when_a_row_changes(self):
        with patch("models.booking.db", fake_db(FakeCursor(rowcount=1))):
            Booking.cancel(1, 5)

    def test_cancel_fails_when_nothing_changes(self):
        with patch("models.booking.db", fake_db(FakeCursor(rowcount=0))):
            with self.assertRaisesRegex(AppError, "cannot be cancelled"):
                Booking.cancel(1, 5)

    def test_remove_only_deletes_cancelled_bookings(self):
        cursor = FakeCursor(rowcount=1)
        with patch("models.booking.db", fake_db(cursor)):
            Booking.remove(1, 5)
        sql, _ = cursor.executed[-1]
        self.assertTrue(sql.startswith("DELETE FROM bookings"))
        self.assertIn("status = 'cancelled'", sql)

    def test_remove_fails_when_nothing_is_deleted(self):
        with patch("models.booking.db", fake_db(FakeCursor(rowcount=0))):
            with self.assertRaisesRegex(AppError, "Only cancelled"):
                Booking.remove(1, 5)


class BookingListTests(unittest.TestCase):
    ROWS = [
        {"class_id": 1, "class_name": "Yoga", "class_date": date(2030, 1, 2),
         "start_time": timedelta(hours=8), "status": "booked", "upcoming": 1},
        {"class_id": 2, "class_name": "HIIT", "class_date": date(2020, 1, 2),
         "start_time": timedelta(hours=9), "status": "cancelled", "upcoming": 0},
        {"class_id": 3, "class_name": "Spin", "class_date": date(2020, 1, 3),
         "start_time": timedelta(hours=9), "status": "booked", "upcoming": 0},
    ]

    def test_rows_become_booking_objects(self):
        with patch("models.booking.query", return_value=self.ROWS):
            bookings = Booking.for_member(7)
        self.assertEqual([b.class_name for b in bookings], ["Yoga", "HIIT", "Spin"])
        self.assertTrue(all(b.member_id == 7 for b in bookings))
        self.assertIs(bookings[0].upcoming, True)

    def test_which_buttons_are_allowed(self):
        with patch("models.booking.query", return_value=self.ROWS):
            upcoming, cancelled, past = Booking.for_member(7)
        self.assertTrue(upcoming.can_cancel)
        self.assertFalse(upcoming.can_remove)
        self.assertTrue(cancelled.can_remove)
        self.assertFalse(cancelled.can_cancel)
        self.assertFalse(past.can_cancel)  # already started
        self.assertFalse(past.can_remove)


class BookingFunctionTests(unittest.TestCase):
    """The functions the screens call return (ok, message)."""

    def test_success_message(self):
        with patch("bookings.Booking.create"):
            self.assertEqual(class_booking(1, 5), (True, "Class booked."))

    def test_error_message_is_passed_on(self):
        with patch("bookings.Booking.create", side_effect=AppError("The class is full.")):
            self.assertEqual(class_booking(1, 5), (False, "The class is full."))

    def test_cancel_and_remove_messages(self):
        with patch("bookings.Booking.cancel"), patch("bookings.Booking.remove"):
            self.assertEqual(class_cancelling(1, 5), (True, "Booking cancelled."))
            self.assertEqual(booking_removing(1, 5), (True, "Booking removed."))


if __name__ == "__main__":
    unittest.main()
