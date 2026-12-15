"""
Main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run Main.py
"""

import re
import streamlit as st
import io
import pyotp
import qrcode
import subprocess
import sys

from app_model.db import DB_PATH, connect_database
from app_model.records import count_records
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

st.set_page_config(page_title="Earthquake Data",page_icon="📈", layout="wide")
init_session()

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


conn = connect_database()
create_user_table(conn)

try:
    needs_data = count_records(conn) == 0
except Exception:
    needs_data = True

if needs_data:
    with st.spinner("Setting up earthquake database for the first time..."):
        raw_csv = DB_PATH.parent / "raw.csv"
        if not raw_csv.exists():
            subprocess.run([sys.executable, "fetch_data.py"], check=True)
        subprocess.run([sys.executable, "load_data.py"], check=True)
    st.rerun()

st.title("Earthquake Data")

if st.session_state["logged_in"]:

    st.subheader("Quick Navigation")
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.page_link("pages/1_Data.py", label="Data", icon="📊", use_container_width=True)
            st.caption("View and filter earthquake records.")

    with col2:
        with st.container(border=True):
            st.page_link("pages/2_Dashboard.py", label="Dashboard", icon="📈", use_container_width=True)
            st.caption("Explore visual charts and trends.")

    with col3:
        with st.container(border=True):
            st.page_link("pages/3_Manage.py", label="Manage", icon="⚙️", use_container_width=True)
            st.caption("Add, edit, or delete database rows.")


else:
    if st.button("Log out"):
        log_out()
        st.rerun()

    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        if "pending_2fa_user" not in st.session_state:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log in")

            if submitted:
                ok, message = login_user(conn, username, password)
                if ok:
                    user = get_user(conn, username.strip())
                    # Check if this user has a 2FA secret saved (user[4])
                    if len(user) > 4 and user[4]:
                        st.session_state["pending_2fa_user"] = user
                        st.rerun()
                    else:
                        # Old user without 2FA -> log them in directly
                        log_in(user[1], user[3])
                        st.rerun()
                else:
                    st.error(message)
        else:
            user = st.session_state["pending_2fa_user"]
            st.info(f"Step 2: Enter the 6-digit code from your Authenticator app for **{user[1]}**.")
            otp_code = st.text_input("6-digit verification code", max_chars=6)

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Verify & Log In", use_container_width=True):
                    totp = pyotp.TOTP(user[4])
                    if totp.verify(otp_code.strip()):
                        del st.session_state["pending_2fa_user"]
                        log_in(user[1], user[3])
                        st.rerun()
                    else:
                        st.error("Invalid or expired 6-digit code.")
            with col2:
                if st.button("Cancel", use_container_width=True):
                    del st.session_state["pending_2fa_user"]
                    st.rerun()



    with register_tab:
        new_name = st.text_input("Choose a username")
        new_password = st.text_input("Choose a password (8+ characters)", type="password")

        score, tips = check_password_strength(new_password)

        if new_password:
            st.progress(score / 5)
            if score <= 2:
                st.error("💔 Weak Password")
            elif score <= 4:
                st.warning("✨ Medium Password")
            else:
                st.success("💖 Strong Password!")
        else:
            st.info("Password requirements:")

        if tips:
            for tip in tips:
                st.write(f"- {tip}")

        confirm = st.text_input("Confirm password", type="password")
        registered = st.button("Register")

        if registered:
            if not new_name.strip():
                st.error("Please enter a username.")
            elif new_password != confirm:
                st.error("The two passwords do not match.")
            elif score <= 2:
                st.error("Please make your password stronger before registering.")
            else:
                secret = pyotp.random_base32()
                ok, message = register_user(conn, new_name.strip(), new_password, secret)
                if ok:
                    conn.commit()
                    st.success(message)
                    uri = pyotp.totp.TOTP(secret).provisioning_uri(
                        name=new_name.strip(),
                        issuer_name="Earthquake Data App",
                    )
                    buf = io.BytesIO()
                    qrcode.make(uri).save(buf, format="PNG")
                    st.image(buf.getvalue(), caption="Scan with Google/Microsoft Authenticator", width=200)
                    st.code(secret, language=None)
                else:
                    st.error(message)


conn.commit()
conn.close()

st.markdown(
    """
    <style>
    [data-testid="stSidebarUserContent"] {
        display: flex;
        flex-direction: column;
        min-height: 75vh;
    }
    [data-testid="stSidebarUserContent"] > div:last-child {
        margin-top: auto;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if st.session_state["logged_in"]:
    with st.sidebar.container():
        st.divider()
        st.success(f"You are logged in as {st.session_state['username']}.")
        if st.button("Logout", key="sidebar_logout", use_container_width=True):
            log_out()
            st.rerun()

