"""Input validation for the registration form."""
import re

from errors import ValidationError

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_PATTERN = re.compile(r"^\+?[0-9 ()-]{5,20}$")
MIN_PASSWORD_LENGTH = 8


def validate_registration(first_name, last_name, email, password, phone=""):
    """Return the cleaned (first_name, last_name, email, phone) or raise ValidationError."""
    first_name, last_name = first_name.strip(), last_name.strip()
    email, phone = email.strip().lower(), phone.strip()

    if not first_name or not last_name:
        raise ValidationError("Enter your first and last name.")
    if len(first_name) > 50 or len(last_name) > 50:
        raise ValidationError("Names can be at most 50 characters.")
    if len(email) > 100 or not EMAIL_PATTERN.match(email):
        raise ValidationError("Enter a valid email address.")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
    if phone and not PHONE_PATTERN.match(phone):
        raise ValidationError("Enter a valid phone number (digits, spaces and + - ( ) only).")
    return first_name, last_name, email, phone
