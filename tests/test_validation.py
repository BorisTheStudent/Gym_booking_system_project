import unittest

from errors import ValidationError
from validation import validate_registration


class RegistrationValidationTests(unittest.TestCase):
    def test_valid_input_is_cleaned(self):
        result = validate_registration("  Ann ", "Lee", "  ANN@Example.com ", "password1", " +358 40 123 ")
        self.assertEqual(result, ("Ann", "Lee", "ann@example.com", "+358 40 123"))

    def test_phone_is_optional(self):
        self.assertEqual(validate_registration("Ann", "Lee", "a@b.co", "password1")[3], "")

    def test_missing_name_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_registration("", "Lee", "a@b.co", "password1")
        with self.assertRaises(ValidationError):
            validate_registration("Ann", "   ", "a@b.co", "password1")

    def test_too_long_name_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_registration("A" * 51, "Lee", "a@b.co", "password1")

    def test_bad_emails_are_rejected(self):
        for email in ["", "plain", "a@b", "a b@c.com", "@c.com", "a@@c.com"]:
            with self.subTest(email=email), self.assertRaises(ValidationError):
                validate_registration("Ann", "Lee", email, "password1")

    def test_short_password_is_rejected(self):
        with self.assertRaisesRegex(ValidationError, "at least 8"):
            validate_registration("Ann", "Lee", "a@b.co", "short")

    def test_bad_phone_is_rejected(self):
        for phone in ["abc12345", "12", "1" * 21]:
            with self.subTest(phone=phone), self.assertRaises(ValidationError):
                validate_registration("Ann", "Lee", "a@b.co", "password1", phone)


if __name__ == "__main__":
    unittest.main()
