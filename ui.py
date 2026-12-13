# """Streamlit screens."""
# from bookings import (
#     booking_removing,
#     class_booking,
#     class_cancelling,
#     members_bookings_list,
# )
# import streamlit as st

# from auth import delete_account, login, register
# from bookings import booking_removing, class_booking, class_cancelling, members_bookings_list
# from classes import available_class_list
# from membership import MEMBERSHIPS, membership_system


# def hhmm(delta):
#     """MySQL TIME arrives as a timedelta."""
#     minutes = int(delta.total_seconds()) // 60
#     return f"{minutes // 60:02d}:{minutes % 60:02d}"


# def flash(result):
#     """Keep a message across the rerun."""
#     st.session_state.flash = result
#     st.rerun()


# def auth_page():
#     log_tab, reg_tab = st.tabs(["Log in", "Register"])
#     with log_tab, st.form("login"):
#         email = st.text_input("Email")
#         password = st.text_input("Password", type="password")
#         if st.form_submit_button("Log in"):
#             member = login(email, password)
#             if member:
#                 st.session_state.member_id = member.member_id
#                 st.session_state.name = member.first_name
#                 st.rerun()
#             st.error("Wrong email or password.")
#     with reg_tab, st.form("register"):
#         first = st.text_input("First name")
#         last = st.text_input("Last name")
#         email = st.text_input("Email")
#         phone = st.text_input("Phone (optional)")
#         password = st.text_input("Password", type="password")
#         if st.form_submit_button("Create account"):
#             ok, message = register(first, last, email, password, phone)
#             (st.success if ok else st.error)(message)


# def classes_tab(member_id):
#     classes = available_class_list()
#     if not classes:
#         st.info("No upcoming classes.")
#     for c in classes:
#         with st.container(border=True):
#             st.subheader(c.class_name)
#             st.write(f"{c.class_date:%d.%m.%Y} at {hhmm(c.start_time)}")
#             st.write(f"Trainer: {c.trainer} ({c.specialty}), {c.trainer_email}")
#             st.write(f"Free spots: {c.free_spots} / {c.capacity}")
#             if st.button("Book", key=f"book_{c.class_id}", disabled=c.is_full):
#                 flash(class_booking(member_id, c.class_id))


# def bookings_tab(member_id):
#     bookings = members_bookings_list(member_id)
#     if not bookings:
#         st.info("You have no bookings yet.")
#     for b in bookings:
#         left, right = st.columns([4, 1])
#         left.write(
#             f"**{b.class_name}**, {b.class_date:%d.%m.%Y} "
#             f"{hhmm(b.start_time)} ({b.status})"
#         )
#         if b.can_cancel:
#             if right.button("Cancel", key=f"cancel_{b.class_id}"):
#                 flash(class_cancelling(member_id, b.class_id))
#         elif b.can_remove:
#             if right.button("Remove", key=f"remove_{b.class_id}"):
#                 flash(booking_removing(member_id, b.class_id))


# def membership_tab(member_id):
#     current = membership_system(member_id)
#     choice = st.radio("Membership", MEMBERSHIPS, index=MEMBERSHIPS.index(current))
#     if st.button("Save membership"):
#         membership_system(member_id, choice)
#         flash((True, f"Membership set to {choice}."))

#     st.divider()
#     st.subheader("Delete account")
#     st.write("This permanently deletes your account, phone numbers and bookings.")
#     confirmed = st.checkbox("I understand this cannot be undone")
#     if st.button("Delete my account", disabled=not confirmed):
#         ok, message = delete_account(member_id)
#         if ok:
#             st.session_state.clear()  # log out
#         flash((ok, message))

"""Streamlit screens: login/register, classes, my bookings and membership."""
import streamlit as st

from auth import delete_account, login, register
from bookings import (
    booking_removing,
    class_booking,
    class_cancelling,
    members_bookings_list,
)
from classes import available_class_list
from membership import MEMBERSHIPS, membership_system

# Possible names for each field in the data from the lower layers.
# The first name that exists is used, so if a screen shows "?" you only
# need to add or fix a name here.
FIELDS = {
    "member_id": ("member_id", "id"),
    "first_name": ("first_name", "name"),
    "class_id": ("class_id", "id"),
    "class_name": ("class_name", "name"),
    "date": ("class_date", "date"),
    "time": ("start_time", "time"),
    "trainer": ("trainer_name", "trainer"),
    "free": ("free_spots", "spots_left", "available_spots", "free"),
    "status": ("status",),
}


# ---------------------------------------------------------------- helpers

def get(item, field, default="?"):
    """Read a field from a dict or an object, trying each possible name."""
    for name in FIELDS[field]:
        if isinstance(item, dict):
            if name in item:
                return item[name]
        elif hasattr(item, name):
            return getattr(item, name)
    return default


def flash(result):
    """Show an (ok, message) result as a toast on the next page run."""
    st.session_state.flash = result
    st.rerun()


# ------------------------------------------------------- login / register

def auth_page():
    """Shown when nobody is logged in."""
    login_tab, register_tab = st.tabs(["Log in", "Register"])
    with login_tab:
        _login_form()
    with register_tab:
        _register_form()


def _login_form():
    with st.form("login_form"):
        email = st.text_input("Email", key="login_email")
        password = st.text_input(
            "Password", type="password", key="login_password")
        submitted = st.form_submit_button("Log in")

    if not submitted:
        return
    member = login(email, password)
    if member is None:
        st.error("Wrong email or password.")
        return
    st.session_state.member_id = get(member, "member_id")
    st.session_state.name = get(member, "first_name")
    st.rerun()


def _register_form():
    with st.form("register_form"):
        first_name = st.text_input("First name")
        last_name = st.text_input("Last name")
        email = st.text_input("Email", key="register_email")
        phone = st.text_input("Phone (optional)")
        password = st.text_input(
            "Password", type="password", key="register_password")
        submitted = st.form_submit_button("Create account")

    if submitted:
        ok, message = register(first_name, last_name, email, password, phone)
        (st.success if ok else st.error)(message)


# ---------------------------------------------------------------- classes

def classes_tab(member_id):
    st.subheader("Upcoming classes")
    classes = available_class_list()
    if not classes:
        st.info("No upcoming classes.")
        return
    for gym_class in classes:
        _class_card(gym_class, member_id)


def _class_card(gym_class, member_id):
    class_id = get(gym_class, "class_id")
    with st.container(border=True):
        details, action = st.columns([4, 1])
        details.markdown(f"**{get(gym_class, 'class_name')}**")
        details.caption(
            f"{get(gym_class, 'date')} at {get(gym_class, 'time')} · "
            f"Trainer: {get(gym_class, 'trainer')} · "
            f"Free spots: {get(gym_class, 'free')}"
        )
        if action.button("Book", key=f"book_{class_id}"):
            flash(class_booking(member_id, class_id))


# --------------------------------------------------------------- bookings

def bookings_tab(member_id):
    st.subheader("My bookings")
    bookings = members_bookings_list(member_id)
    if not bookings:
        st.info("You have no bookings yet.")
        return
    for booking in bookings:
        _booking_card(booking, member_id)


def _booking_card(booking, member_id):
    class_id = get(booking, "class_id")
    status = get(booking, "status")
    with st.container(border=True):
        details, actions = st.columns([3, 2])
        details.markdown(f"**{get(booking, 'class_name')}**")
        details.caption(
            f"{get(booking, 'date')} at {get(booking, 'time')} · Status: {status}"
        )

        if status == "booked":
            if actions.button("Cancel", key=f"cancel_{class_id}"):
                flash(class_cancelling(member_id, class_id))
        elif status == "cancelled":
            rebook, remove = actions.columns(2)
            if rebook.button("Rebook", key=f"rebook_{class_id}"):
                flash(class_booking(member_id, class_id))
            if remove.button("Remove", key=f"remove_{class_id}"):
                flash(booking_removing(member_id, class_id))


# ------------------------------------------------------------- membership

def membership_tab(member_id):
    _plan_section(member_id)
    st.divider()
    _delete_section(member_id)


def _plan_section(member_id):
    st.subheader("Membership")
    current = membership_system(member_id)
    st.write(f"Current plan: **{current}**")

    choice = st.selectbox(
        "Change plan",
        MEMBERSHIPS,
        index=MEMBERSHIPS.index(current),
        key="plan_choice",
    )
    if st.button("Save plan"):
        membership_system(member_id, choice)
        flash((True, f"Membership changed to {choice}."))


def _delete_section(member_id):
    st.subheader("Delete account")
    st.caption("This removes your account and all your bookings.")
    confirmed = st.checkbox(
        "I understand this cannot be undone", key="confirm_delete")

    if st.button("Delete my account", disabled=not confirmed):
        ok, message = delete_account(member_id)
        if ok:
            st.session_state.clear()  # log out
        flash((ok, message))
