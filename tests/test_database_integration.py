"""Tests that use a real MySQL server. They are skipped unless RUN_DB_TESTS=1.

They create a separate database called gym_db_test from sql/schema.sql and delete it
afterwards, so your real gym_db is never touched. Uses the same DB_HOST, DB_USER and
DB_PASSWORD environment variables as the app.
"""
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import mysql.connector

import security
from auth import delete_account
from bookings import class_booking, class_cancelling
from classes import available_class_list
from database import db, query
from errors import AppError
from membership import membership_system
from models import Booking, Member

RUN = os.getenv("RUN_DB_TESTS") == "1"
TEST_DB = "gym_db_test"
SCHEMA = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"


def count(table):
    return query(f"SELECT COUNT(*) AS n FROM {table}")[0]["n"]


@unittest.skipUnless(RUN, "set RUN_DB_TESTS=1 to run the tests that need a MySQL server")
@patch.object(security, "ITERATIONS", 1000)  # fast hashing
class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert TEST_DB != "gym_db"
        cls.admin = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
        )
        script = SCHEMA.read_text(encoding="utf-8").replace("gym_db", TEST_DB)
        script = "\n".join(l for l in script.splitlines() if not l.strip().startswith("--"))
        cursor = cls.admin.cursor()
        for statement in script.split(";"):
            if statement.strip():
                cursor.execute(statement)
        cursor.close()
        os.environ["DB_NAME"] = TEST_DB  # the app code now talks to the test database

    @classmethod
    def tearDownClass(cls):
        cursor = cls.admin.cursor()
        cursor.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
        cursor.close()
        cls.admin.close()
        os.environ.pop("DB_NAME", None)

    def setUp(self):
        """Empty tables, then one trainer and one class (capacity 1) tomorrow at 10:00."""
        with db() as cur:
            for table in ("bookings", "member_phones", "members", "classes", "trainers"):
                cur.execute(f"DELETE FROM {table}")
            cur.execute(
                "INSERT INTO trainers (first_name, last_name, specialty, email) "
                "VALUES ('Test', 'Trainer', 'Yoga', 'trainer@gym.example')"
            )
            trainer_id = cur.lastrowid
            cur.execute(
                "INSERT INTO classes (class_name, trainer_id, class_date, start_time, capacity) "
                "VALUES ('Test class', %s, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '10:00:00', 1)",
                (trainer_id,),
            )
            self.class_id = cur.lastrowid

    def new_member(self, email):
        return Member.register("Test", "User", email, "password1", "0401234567")

    def test_register_and_login(self):
        member = self.new_member("ann@example.com")
        self.assertEqual(Member.authenticate("ANN@example.com", "password1").member_id, member.member_id)
        self.assertIsNone(Member.authenticate("ann@example.com", "wrong-password"))
        self.assertEqual(count("member_phones"), 1)
        with self.assertRaisesRegex(AppError, "already registered"):
            self.new_member("ann@example.com")

    def test_booking_rules(self):
        ann, ben = self.new_member("ann@example.com"), self.new_member("ben@example.com")
        self.assertEqual(class_booking(ann.member_id, self.class_id), (True, "Class booked."))
        self.assertEqual(class_booking(ann.member_id, self.class_id),
                         (False, "You have already booked this class."))
        self.assertEqual(class_booking(ben.member_id, self.class_id), (False, "The class is full."))
        self.assertEqual(available_class_list()[0].free_spots, 0)

        self.assertEqual(class_cancelling(ann.member_id, self.class_id), (True, "Booking cancelled."))
        self.assertEqual(available_class_list()[0].free_spots, 1)
        self.assertEqual(class_booking(ben.member_id, self.class_id), (True, "Class booked."))
        self.assertEqual(class_booking(ann.member_id, self.class_id), (False, "The class is full."))

    def test_cancelled_booking_can_be_rebooked_and_removed(self):
        ann = self.new_member("ann@example.com")
        Booking.create(ann.member_id, self.class_id)
        Booking.cancel(ann.member_id, self.class_id)
        Booking.create(ann.member_id, self.class_id)  # reuses the same row
        self.assertEqual(count("bookings"), 1)
        self.assertEqual(Booking.for_member(ann.member_id)[0].status, "booked")

        with self.assertRaises(AppError):  # a booked class cannot be removed
            Booking.remove(ann.member_id, self.class_id)
        Booking.cancel(ann.member_id, self.class_id)
        Booking.remove(ann.member_id, self.class_id)
        self.assertEqual(Booking.for_member(ann.member_id), [])

    def test_membership_change_is_saved(self):
        ann = self.new_member("ann@example.com")
        self.assertEqual(membership_system(ann.member_id), "basic")
        membership_system(ann.member_id, "premium")
        self.assertEqual(Member.get(ann.member_id).membership, "premium")

    def test_deleting_an_account_removes_phones_and_bookings(self):
        ann = self.new_member("ann@example.com")
        Booking.create(ann.member_id, self.class_id)
        self.assertEqual(delete_account(ann.member_id), (True, "Your account has been deleted."))
        self.assertEqual((count("members"), count("member_phones"), count("bookings")), (0, 0, 0))


if __name__ == "__main__":
    unittest.main()
