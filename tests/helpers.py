"""Stand-ins for the database, so most tests run without a MySQL server."""
from contextlib import contextmanager


class FakeCursor:
    """Records the SQL that is run and returns the rows you give it.

    one:   rows returned by successive fetchone() calls (None when used up)
    error: an exception raised by the first execute(), e.g. a duplicate-key error
    """

    def __init__(self, one=(), rowcount=1, lastrowid=1, error=None):
        self._one = list(one)
        self.rowcount = rowcount
        self.lastrowid = lastrowid
        self.error = error
        self.executed = []

    def execute(self, sql, params=()):
        self.executed.append((" ".join(sql.split()), params))
        if self.error:
            raise self.error

    def fetchone(self):
        return self._one.pop(0) if self._one else None


def fake_db(cursor):
    """A replacement for database.db() that hands out the given cursor."""

    @contextmanager
    def db():
        yield cursor

    return db
