"""Member: a gym member (tables members and member_phones)."""
from dataclasses import dataclass

import mysql.connector

from database import db, query
from errors import AppError, ValidationError
from security import check_password, hash_password
from validation import validate_registration


@dataclass
class Member:
    member_id: int
    first_name: str
    last_name: str
    email: str
    membership: str = "basic"

    MEMBERSHIPS = ("basic", "premium")

    # ----- Read -----
    @classmethod
    def from_row(cls, row):
        return cls(
            member_id=row["member_id"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=row["email"],
            membership=row["membership"],
        )

    @classmethod
    def get(cls, member_id):
        rows = query("SELECT * FROM members WHERE member_id = %s", (member_id,))
        if not rows:
            raise AppError("Member not found.")
        return cls.from_row(rows[0])

    @classmethod
    def authenticate(cls, email, password):
        """Return the Member if the email and password are correct, otherwise None."""
        rows = query("SELECT * FROM members WHERE email = %s", (email.strip().lower(),))
        if rows and rows[0]["password_hash"] and check_password(password, rows[0]["password_hash"]):
            return cls.from_row(rows[0])
        return None

    # ----- Create -----
    @classmethod
    def register(cls, first_name, last_name, email, password, phone=""):
        """Validate the input and save a new member. Raises AppError on a problem."""
        first_name, last_name, email, phone = validate_registration(
            first_name, last_name, email, password, phone
        )
        password_hash = hash_password(password)
        try:
            with db() as cur:
                cur.execute(
                    "INSERT INTO members (first_name, last_name, email, password_hash) "
                    "VALUES (%s, %s, %s, %s)",
                    (first_name, last_name, email, password_hash),
                )
                member_id = cur.lastrowid
                if phone:
                    cur.execute(
                        "INSERT INTO member_phones (member_id, phone) VALUES (%s, %s)",
                        (member_id, phone),
                    )
        except mysql.connector.IntegrityError:
            raise AppError("That email is already registered.") from None
        except mysql.connector.DataError:
            raise AppError("One of the fields is too long.") from None
        return cls(member_id, first_name, last_name, email)

    # ----- Update -----
    def set_membership(self, membership):
        if membership not in self.MEMBERSHIPS:
            raise ValidationError("Unknown membership.")
        with db() as cur:
            cur.execute(
                "UPDATE members SET membership = %s WHERE member_id = %s",
                (membership, self.member_id),
            )
        self.membership = membership

    # ----- Delete -----
    def delete(self):
        """Delete the account. Phones and bookings are removed by the database (ON DELETE CASCADE)."""
        with db() as cur:
            cur.execute("DELETE FROM members WHERE member_id = %s", (self.member_id,))
            if not cur.rowcount:
                raise AppError("Account not found.")
