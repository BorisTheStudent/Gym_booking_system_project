import unittest
from unittest.mock import patch

import security


@patch.object(security, "ITERATIONS", 1000)  # fast; the real value is much higher
class PasswordTests(unittest.TestCase):
    def test_correct_password_is_accepted(self):
        stored = security.hash_password("secret123")
        self.assertTrue(security.check_password("secret123", stored))

    def test_wrong_password_is_rejected(self):
        stored = security.hash_password("secret123")
        self.assertFalse(security.check_password("Secret123", stored))

    def test_password_is_not_stored_as_plain_text(self):
        self.assertNotIn("secret123", security.hash_password("secret123"))

    def test_same_password_gets_different_hashes(self):
        self.assertNotEqual(security.hash_password("secret123"), security.hash_password("secret123"))


if __name__ == "__main__":
    unittest.main()
