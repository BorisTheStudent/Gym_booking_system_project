"""Login, registration and account deletion."""
from errors import as_result
from models import Member


def login(username, password):
    """Username is the email. Returns the Member, or None."""
    return Member.authenticate(username, password)


def register(first_name, last_name, email, password, phone=""):
    """Returns (ok, message)."""
    return as_result(
        lambda: Member.register(first_name, last_name, email, password, phone),
        "Account created. You can now log in.",
    )


def delete_account(member_id):
    """Delete the member and everything that belongs to them. Returns (ok, message)."""
    return as_result(lambda: Member.get(member_id).delete(), "Your account has been deleted.")
