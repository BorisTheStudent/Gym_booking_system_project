"""Membership plans."""
from database import db

MEMBERSHIPS = ["basic", "premium"]


def membership_system(member_id, membership=None):
    """Update the membership if one is given, then return the current one."""
    with db() as cur:
        if membership in MEMBERSHIPS:
            cur.execute(
                "UPDATE members SET membership = %s WHERE member_id = %s",
                (membership, member_id),
            )
        cur.execute("SELECT membership FROM members WHERE member_id = %s", (member_id,))
        return cur.fetchone()["membership"]
