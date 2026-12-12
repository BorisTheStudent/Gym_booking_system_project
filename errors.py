"""Application errors and a helper that turns them into (ok, message) results."""


class AppError(Exception):
    """An error whose message is safe to show to the user."""


class ValidationError(AppError):
    """The user entered something invalid."""


def as_result(action, success_message):
    """Run action(). Return (True, success_message) or (False, error message)."""
    try:
        action()
    except AppError as err:
        return False, str(err)
    return True, success_message
