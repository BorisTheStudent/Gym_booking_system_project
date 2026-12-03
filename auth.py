"""Passwords, login and registration."""
import hashlib
import hmac
import os

import mysql.connector

from database import db, query


def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)
    return f"{salt.hex()}${digest.hex()}"


def check_password(password, stored):
    salt_hex = stored.split("$")[0]
    return hmac.compare_digest(hash_password(password, bytes.fromhex(salt_hex)), stored)


def login(username, password):
    """Username is the email. Returns the member row, or None."""
    rows = query("SELECT * FROM members WHERE email = %s", (username.strip().lower(),))
    if rows and rows[0]["password_hash"] and check_password(password, rows[0]["password_hash"]):
        return rows[0]
    return None


def register(first_name, last_name, email, password, phone=""):
    first_name, last_name = first_name.strip(), last_name.strip()
    email, phone = email.strip().lower(), phone.strip()
    if not (first_name and last_name and "@" in email):
        return False, "Enter your name and a valid email."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    try:
        with db() as cur:
            cur.execute(
                "INSERT INTO members (first_name, last_name, email, password_hash) "
                "VALUES (%s, %s, %s, %s)",
                (first_name, last_name, email, hash_password(password)),
            )
            if phone:
                cur.execute(
                    "INSERT INTO member_phones (member_id, phone) VALUES (%s, %s)",
                    (cur.lastrowid, phone),
                )
    except mysql.connector.IntegrityError:
        return False, "That email is already registered."
    except mysql.connector.DataError:
        return False, "One of the fields is too long."
    return True, "Account created. You can now log in."
