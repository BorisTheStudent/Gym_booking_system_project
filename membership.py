"""Membership plans."""
from models import Member

MEMBERSHIPS = list(Member.MEMBERSHIPS)


def membership_system(member_id, membership=None):
    """Update the membership if one is given, then return the current one."""
    member = Member.get(member_id)
    if membership in MEMBERSHIPS:
        member.set_membership(membership)
    return member.membership
