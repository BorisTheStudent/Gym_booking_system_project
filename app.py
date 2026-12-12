"""Entry point. Run with: python -m streamlit run app.py"""
import mysql.connector
import streamlit as st

from classes import trainers_info
from database import friendly_error
from errors import AppError
from ui import auth_page, bookings_tab, classes_tab, membership_tab


def main():
    st.set_page_config(page_title="Sport Class Booking")
    st.title("Sport Class Booking")
    try:
        show_page()
    except mysql.connector.Error as err:
        st.error(friendly_error(err))
    except AppError as err:
        st.error(str(err))


def show_page():
    if "flash" in st.session_state:
        ok, message = st.session_state.pop("flash")
        st.toast(message, icon="✅" if ok else "❌")

    if "member_id" not in st.session_state:
        auth_page()
        return

    member_id = st.session_state.member_id
    st.sidebar.write(f"Logged in as {st.session_state.name}")
    if st.sidebar.button("Log out"):
        st.session_state.clear()
        st.rerun()

    t1, t2, t3, t4 = st.tabs(["Classes", "My bookings", "Trainers", "Membership"])
    with t1:
        classes_tab(member_id)
    with t2:
        bookings_tab(member_id)
    with t3:
        st.dataframe(trainers_info(), hide_index=True)
    with t4:
        membership_tab(member_id)


if __name__ == "__main__":
    main()
