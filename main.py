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
import random
import smtplib

from email.message import EmailMessage
from app_model.db import DB_PATH, connect_database
from app_model.records import count_records
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out, apply_custom_theme
from app_model.users import get_user, login_user, register_user, update_role, delete_user, update_password

st.set_page_config(page_title="Earthquake Data",page_icon="📈", layout="wide")
init_session()
apply_custom_theme()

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

def send_email_otp(recipient_email, code):
    sender = st.secrets.get("SMTP_EMAIL")
    password = st.secrets.get("SMTP_PASSWORD")
    if not sender or not password:
        return False, "SMTP email credentials are not configured in secrets.toml."

    msg = EmailMessage()
    msg["Subject"] = "Earthquake Data App — Your 6-Digit Verification Code"
    msg["From"] = sender
    msg["To"] = recipient_email
    msg.set_content(f"Your verification code is: {code}\n\nEnter this code in the app to finish logging in.")

    try:
        smtp_host = "smtp." +"gmail.com"
        with smtplib.SMTP_SSL(smtp_host, 465) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)
        return True, "Code sent!"
    except Exception as e:
        return False, f"Failed to send email: {e}"



conn = connect_database()
create_user_table(conn)

if not get_user(conn, "admin"):
    register_user(conn, "admin", "AdminPass123!")
    update_role(conn, "admin", "admin")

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
    col1, col2, col3, col4 = st.columns(4)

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

    with col4:
        with st.container(border=True):
            st.page_link("pages/5_Profile_Settings.py", label="Profile & Settings", icon="👤", use_container_width=True)
            st.caption("Manage profile, 2FA, and tools.")


else:
    st.info("Please log in or register to access the earthquake data.")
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
                    has_totp = len(user) > 4 and bool(user[4])
                    has_email = len(user) > 5 and bool(user[5])

                    if has_totp:
                        st.session_state["pending_2fa_user"] = user
                        st.session_state["2fa_mode"] = "totp"
                        st.rerun()
                    elif has_email:
                        code = f"{random.randint(100000, 999999)}"
                        sent, mail_msg = send_email_otp(user[5], code)
                        if sent:
                            st.session_state["pending_2fa_user"] = user
                            st.session_state["2fa_mode"] = "email"
                            st.session_state["email_otp_code"] = code
                            st.rerun()
                        else:
                            st.error(mail_msg)
                    else:
                        log_in(user[1], user[3])
                        st.rerun()
                else:
                    st.error(message)
        else:
            user = st.session_state["pending_2fa_user"]
            mode = st.session_state.get("2fa_mode", "totp")

            if mode == "email":
                st.info(f"Step 2: Enter the 6-digit code sent to **{user[5]}**.")
            else:
                st.info(f"Step 2: Enter the 6-digit code from your Authenticator app for **{user[1]}**.")

            otp_code = st.text_input("6-digit verification code", max_chars=6)

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Verify & Log In", use_container_width=True):
                    if mode == "totp":
                        valid = pyotp.TOTP(user[4]).verify(otp_code.strip())
                    else:
                        valid = otp_code.strip() == st.session_state.get("email_otp_code")

                    if valid:
                        for key in ("pending_2fa_user", "2fa_mode", "email_otp_code"):
                            st.session_state.pop(key, None)
                        log_in(user[1], user[3])
                        st.rerun()
                    else:
                        st.error("Invalid or expired 6-digit code.")
            with col2:
                if st.button("Cancel", use_container_width=True):
                    for key in ("pending_2fa_user", "2fa_mode", "email_otp_code"):
                        st.session_state.pop(key, None)
                    st.rerun()

                # Add right below the login form inside `with login_tab:` (when not in pending_2fa_user):
        with st.expander("🔑 Forgot Password?"):
            reset_user = st.text_input("Enter your username", key="reset_username")

            if st.button("Send / Verify Reset Code", key="start_reset_btn"):
                found = get_user(conn, reset_user.strip())
                if not found:
                    st.error("No account found with that username.")
                else:
                    has_totp = len(found) > 4 and bool(found[4])
                    has_email = len(found) > 5 and bool(found[5])

                    if has_totp:
                        st.session_state["reset_target"] = found
                        st.session_state["reset_mode"] = "totp"
                        st.info("Enter the 6-digit code from your Authenticator app below.")
                    elif has_email:
                        code = f"{random.randint(100000, 999999)}"
                        sent, mail_msg = send_email_otp(found[5], code)
                        if sent:
                            st.session_state["reset_target"] = found
                            st.session_state["reset_mode"] = "email"
                            st.session_state["reset_email_code"] = code
                            st.success(f"6-digit reset code sent to **{found[5]}**.")
                        else:
                            st.error(mail_msg)
                    else:
                        st.warning("This account has no 2FA or email linked for self-service reset.")

            if "reset_target" in st.session_state:
                target = st.session_state["reset_target"]
                rmode = st.session_state.get("reset_mode")
                reset_otp = st.text_input("6-digit verification code", max_chars=6, key="reset_otp")
                new_reset_pw = st.text_input("New password (8+ characters)", type="password", key="reset_new_pw")
                confirm_reset_pw = st.text_input("Confirm new password", type="password", key="reset_confirm_pw")

                r_score, r_tips = check_password_strength(new_reset_pw)
                if new_reset_pw and r_tips:
                    for tip in r_tips:
                        st.caption(f"- {tip}")

                if st.button("Reset Password", type="primary", key="confirm_reset_btn"):
                    if rmode == "totp":
                        code_ok = pyotp.TOTP(target[4]).verify(reset_otp.strip())
                    else:
                        code_ok = reset_otp.strip() == st.session_state.get("reset_email_code")

                    if not code_ok:
                        st.error("Invalid or expired 6-digit code.")
                    elif new_reset_pw != confirm_reset_pw:
                        st.error("Passwords do not match.")
                    elif r_score <= 2:
                        st.error("Please choose a stronger password.")
                    else:
                        ok, msg = update_password(conn, target[1], new_reset_pw)
                        if ok:
                            for k in ("reset_target", "reset_mode", "reset_email_code"):
                                st.session_state.pop(k, None)
                            st.success(msg)
                        else:
                            st.error(msg)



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

        # Choose 2FA method
        two_fa_method = st.radio(
            "Two-Step Verification Method",
            ["Authenticator App (QR Code or Mobile Setup Key)", "Email Verification Code"],
            horizontal=True,
        )
        user_email = ""
        if two_fa_method == "Email Verification Code":
            user_email = st.text_input("Enter your email address")

        registered = st.button("Register")

        if registered:
            if not new_name.strip():
                st.error("Please enter a username.")
            elif new_password != confirm:
                st.error("The two passwords do not match.")
            elif score <= 2:
                st.error("Please make your password stronger before registering.")
            elif two_fa_method == "Email Verification Code" and "@" not in user_email:
                st.error("Please enter a valid email address.")
            else:
                if two_fa_method == "Authenticator App (QR Code or Mobile Setup Key)":
                    secret = pyotp.random_base32()
                    ok, message = register_user(conn, new_name.strip(), new_password, totp_secret=secret)
                    if ok:
                        conn.commit()
                        st.success(message)
                        uri = pyotp.totp.TOTP(secret).provisioning_uri(
                            name=new_name.strip(),
                            issuer_name="Earthquake Data App",
                        )
                        buf = io.BytesIO()
                        qrcode.make(uri).save(buf, format="PNG")
                        st.image(buf.getvalue(), caption="Desktop: Scan QR code", width=200)
                        st.info("📱 **On a phone?** Tap **Open in Authenticator** or copy the setup key below:")
                        st.link_button("📲 Open in Authenticator App", uri)
                        st.code(secret, language=None)
                    else:
                        st.error(message)
                else:
                    ok, message = register_user(conn, new_name.strip(), new_password, email=user_email.strip())
                    if ok:
                        conn.commit()
                        st.success(f"{message} Verification codes will be sent to **{user_email.strip()}** at login.")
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

