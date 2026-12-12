"""Streamlit screens."""
import streamlit as st

from auth import delete_account, login, register
from bookings import booking_removing, class_booking, class_cancelling, members_bookings_list
from classes import available_class_list
from membership import MEMBERSHIPS, membership_system


def hhmm(delta):
    """MySQL TIME arrives as a timedelta."""
    minutes = int(delta.total_seconds()) // 60
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def flash(result):
    """Keep a message across the rerun."""
    st.session_state.flash = result
    st.rerun()


def auth_page():
    log_tab, reg_tab = st.tabs(["Log in", "Register"])
    with log_tab, st.form("login"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            member = login(email, password)
            if member:
                st.session_state.member_id = member.member_id
                st.session_state.name = member.first_name
                st.rerun()
            st.error("Wrong email or password.")
    with reg_tab, st.form("register"):
        first = st.text_input("First name")
        last = st.text_input("Last name")
        email = st.text_input("Email")
        phone = st.text_input("Phone (optional)")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Create account"):
            ok, message = register(first, last, email, password, phone)
            (st.success if ok else st.error)(message)


def classes_tab(member_id):
    classes = available_class_list()
    if not classes:
        st.info("No upcoming classes.")
    for c in classes:
        with st.container(border=True):
            st.subheader(c.class_name)
            st.write(f"{c.class_date:%d.%m.%Y} at {hhmm(c.start_time)}")
            st.write(f"Trainer: {c.trainer} ({c.specialty}), {c.trainer_email}")
            st.write(f"Free spots: {c.free_spots} / {c.capacity}")
            if st.button("Book", key=f"book_{c.class_id}", disabled=c.is_full):
                flash(class_booking(member_id, c.class_id))


def bookings_tab(member_id):
    bookings = members_bookings_list(member_id)
    if not bookings:
        st.info("You have no bookings yet.")
    for b in bookings:
        left, right = st.columns([4, 1])
        left.write(
            f"**{b.class_name}**, {b.class_date:%d.%m.%Y} "
            f"{hhmm(b.start_time)} ({b.status})"
        )
        if b.can_cancel:
            if right.button("Cancel", key=f"cancel_{b.class_id}"):
                flash(class_cancelling(member_id, b.class_id))
        elif b.can_remove:
            if right.button("Remove", key=f"remove_{b.class_id}"):
                flash(booking_removing(member_id, b.class_id))


def membership_tab(member_id):
    current = membership_system(member_id)
    choice = st.radio("Membership", MEMBERSHIPS, index=MEMBERSHIPS.index(current))
    if st.button("Save membership"):
        membership_system(member_id, choice)
        flash((True, f"Membership set to {choice}."))

    st.divider()
    st.subheader("Delete account")
    st.write("This permanently deletes your account, phone numbers and bookings.")
    confirmed = st.checkbox("I understand this cannot be undone")
    if st.button("Delete my account", disabled=not confirmed):
        ok, message = delete_account(member_id)
        if ok:
            st.session_state.clear()  # log out
        flash((ok, message))
