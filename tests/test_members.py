import unittest
from unittest.mock import patch

import mysql.connector

import security
from auth import delete_account, register
from errors import AppError, ValidationError
from membership import membership_system
from models import Member
from tests.helpers import FakeCursor, fake_db


def member_row(**changes):
    row = {"member_id": 3, "first_name": "Ann", "last_name": "Lee", "email": "ann@example.com",
           "membership": "basic", "password_hash": None}
    return {**row, **changes}


class LoginTests(unittest.TestCase):
    def setUp(self):
        # Fast hashing for the tests. Started here so it also covers the hash made below.
        patcher = patch.object(security, "ITERATIONS", 1000)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.row = member_row(password_hash=security.hash_password("password1"))

    def test_correct_password_logs_in(self):
        with patch("models.member.query", return_value=[self.row]):
            member = Member.authenticate("  ANN@example.com ", "password1")
        self.assertEqual((member.member_id, member.first_name), (3, "Ann"))

    def test_wrong_password_is_rejected(self):
        with patch("models.member.query", return_value=[self.row]):
            self.assertIsNone(Member.authenticate("ann@example.com", "wrong-password"))

    def test_unknown_email_is_rejected(self):
        with patch("models.member.query", return_value=[]):
            self.assertIsNone(Member.authenticate("nobody@example.com", "password1"))

    def test_member_without_password_cannot_log_in(self):
        with patch("models.member.query", return_value=[member_row(password_hash=None)]):
            self.assertIsNone(Member.authenticate("ann@example.com", ""))


@patch.object(security, "ITERATIONS", 1000)
class RegisterTests(unittest.TestCase):
    def register_with(self, cursor, phone=""):
        with patch("models.member.db", fake_db(cursor)):
            return Member.register("Ann", "Lee", "Ann@Example.com", "password1", phone)

    def test_new_member_is_saved(self):
        cursor = FakeCursor(lastrowid=42)
        member = self.register_with(cursor)
        self.assertEqual((member.member_id, member.email), (42, "ann@example.com"))
        self.assertEqual(len(cursor.executed), 1)
        sql, params = cursor.executed[0]
        self.assertTrue(sql.startswith("INSERT INTO members"))
        self.assertNotIn("password1", params)  # only the hash is stored

    def test_phone_is_saved_when_given(self):
        cursor = FakeCursor(lastrowid=42)
        self.register_with(cursor, phone="0401234567")
        sql, params = cursor.executed[1]
        self.assertTrue(sql.startswith("INSERT INTO member_phones"))
        self.assertEqual(params, (42, "0401234567"))

    def test_duplicate_email_gives_a_friendly_error(self):
        cursor = FakeCursor(error=mysql.connector.IntegrityError("Duplicate entry"))
        with self.assertRaisesRegex(AppError, "already registered"):
            self.register_with(cursor)

    def test_too_long_value_gives_a_friendly_error(self):
        cursor = FakeCursor(error=mysql.connector.DataError("Data too long"))
        with self.assertRaisesRegex(AppError, "too long"):
            self.register_with(cursor)

    def test_invalid_input_never_reaches_the_database(self):
        cursor = FakeCursor()
        with patch("models.member.db", fake_db(cursor)):
            with self.assertRaises(ValidationError):
                Member.register("Ann", "Lee", "not-an-email", "password1")
        self.assertEqual(cursor.executed, [])

    def test_register_function_returns_ok_and_message(self):
        with patch("auth.Member.register"):
            self.assertEqual(register("Ann", "Lee", "a@b.co", "password1"),
                             (True, "Account created. You can now log in."))
        with patch("auth.Member.register", side_effect=AppError("That email is already registered.")):
            self.assertEqual(register("Ann", "Lee", "a@b.co", "password1"),
                             (False, "That email is already registered."))


class MembershipTests(unittest.TestCase):
    def test_membership_is_updated(self):
        cursor = FakeCursor()
        member = Member(3, "Ann", "Lee", "ann@example.com")
        with patch("models.member.db", fake_db(cursor)):
            member.set_membership("premium")
        self.assertEqual(member.membership, "premium")
        self.assertEqual(cursor.executed[0][1], ("premium", 3))

    def test_unknown_membership_is_rejected(self):
        member = Member(3, "Ann", "Lee", "ann@example.com")
        with self.assertRaises(ValidationError):
            member.set_membership("platinum")
        self.assertEqual(member.membership, "basic")

    def test_membership_function_reads_and_updates(self):
        with patch("models.member.query", return_value=[member_row(membership="basic")]):
            self.assertEqual(membership_system(3), "basic")
        with patch("models.member.query", return_value=[member_row()]), \
                patch("models.member.db", fake_db(FakeCursor())):
            self.assertEqual(membership_system(3, "premium"), "premium")


class DeleteAccountTests(unittest.TestCase):
    def test_account_is_deleted(self):
        cursor = FakeCursor(rowcount=1)
        with patch("models.member.db", fake_db(cursor)):
            Member(3, "Ann", "Lee", "ann@example.com").delete()
        self.assertEqual(cursor.executed, [("DELETE FROM members WHERE member_id = %s", (3,))])

    def test_missing_account_gives_an_error(self):
        with patch("models.member.db", fake_db(FakeCursor(rowcount=0))):
            with self.assertRaisesRegex(AppError, "not found"):
                Member(3, "Ann", "Lee", "ann@example.com").delete()

    def test_delete_account_function(self):
        with patch("models.member.query", return_value=[member_row()]), \
                patch("models.member.db", fake_db(FakeCursor(rowcount=1))):
            self.assertEqual(delete_account(3), (True, "Your account has been deleted."))
        with patch("models.member.query", return_value=[]):
            self.assertEqual(delete_account(3), (False, "Member not found."))


if __name__ == "__main__":
    unittest.main()
