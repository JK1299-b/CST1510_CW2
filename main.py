"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import re
import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

st.set_page_config(page_title="Earthquake Data App", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

st.title("Earthquake Data App")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    st.sidebar.button("Logout")
    with st.expander("How to use this app"):
        st.write("This is a simple data app for managing your data." \
        " You can view the data, create charts and manage the records." \
        " The data is stored in a SQLite database. You can add, edit and delete rows." \
        " You can also register and log in to the app. The app is built with Streamlit and Python. The code is available on GitHub.")


with st.expander("Advanced"):
    st.write("Extra options")

    if st.button("Log out"):
        log_out()
        st.rerun()
    else:
        login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
            
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)


st.set_page_config(page_title="My Cute App", page_icon="🌸")


def check_password_strength(password):
  score = 0
  tips = []

  if len(password) >= 8:
    score += 1
  else:
    tips.append("Use at least 8 characters")

  if re.search(r"[A-Z]", password):
    score += 1
  else:
    tips.append("Add an uppercase letter (A-Z)")

  if re.search(r"[a-z]", password):
    score += 1
  else:
    tips.append("Add a lowercase letter (a-z)")

  if re.search(r"\d", password):
    score += 1
  else:
    tips.append("Add a number (0-9)")

  if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
    score += 1
  else:
    tips.append("Add a special character (!@#$)")

  return score, tips


# Create your tabs
tab1, tab2 = st.tabs(["🏠 Main App", "🔐 Password Checker"])

with tab1:
  st.header("Welcome!")
  st.write("Your main app content goes here.")

with tab2:
  st.header("Password Strength Checker")
  password = st.text_input("Enter a password to test", type="password")

  if password:
    score, tips = check_password_strength(password)

    # Progress bar from 0.0 to 1.0
    st.progress(score / 5)

    # Display strength result
    if score <= 2:
      st.error("💔 Weak Password")
    elif score <= 4:
      st.warning("✨ Medium Password")
    else:
      st.success("💖 Strong Password!")

    # Show helpful feedback if not yet strong
    if tips:
      st.write("**How to make it stronger:**")
      for tip in tips:
        st.write(f"- {tip}")


conn.close()