"""Database connection helpers."""
import logging
import os
from contextlib import contextmanager

import mysql.connector

log = logging.getLogger(__name__)


def friendly_error(err):
    """Short message for the user. The full error goes to the terminal only."""
    log.error("Database error", exc_info=err)
    if err.errno == 1045:  # access denied
        return "Incorrect username or password for the database."
    if err.errno in (2003, 2002, 2006, 2013):  # server not reachable
        return "Cannot connect to the database. Please try again later."
    return "A database error occurred. Please try again."


@contextmanager
def db():
    """One transaction: commit on success, roll back on error."""
    conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
    )
    cur = conn.cursor(dictionary=True, buffered=True)
    try:
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def query(sql, params=()):
    """Run a SELECT and return all rows as dictionaries."""
    with db() as cur:
        cur.execute(sql, params)
        return cur.fetchall()
