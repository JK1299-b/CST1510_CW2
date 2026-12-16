"""
pages/5_Profile_Settings.py - Combined Profile, Security & Admin Settings Hub.
"""

import io
import re
import subprocess
import sys

import pandas as pd
import pyotp
import qrcode
import streamlit as st

from app_model.db import DB_PATH, connect_database
from app_model.records import count_records
from app_model.schema import create_user_table
from app_model.session import GRADIENT_THEMES, SOLID_THEMES, apply_custom_theme, log_out, require_login, apply_custom_theme, log_out, require_login
from app_model.users import (
    delete_user,
    get_all_users,
    get_user,
    login_user,
    update_2fa,
    update_password,
    update_role,
    update_profile,
)

st.set_page_config(page_title="Profile & Settings", page_icon="👤", layout="wide")
require_login()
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

conn = connect_database()
create_user_table(conn)

username = st.session_state["username"]
user = get_user(conn, username)

if not user:
    st.error("Could not load user profile.")
    conn.close()
    st.stop()

# Unpack user tuple safely across legacy and updated schemas
user_id = user[0]
db_username = user[1]
user_role = user[3] or "user"
totp_secret = user[4] if len(user) > 4 else None
user_email = user[5] if len(user) > 5 else None
user_bio = user[6] if len(user) > 6 else None
preferred_region = user[7] if len(user) > 7 else None

if totp_secret:
    two_fa_status = "Authenticator App (TOTP)"
elif user_email:
    two_fa_status = f"Email OTP ({user_email})"
else:
    two_fa_status = "Not Enabled"

st.title("👤 Profile & Settings")
st.caption("Manage your profile details, security & two-step verification, and system preferences.")

profile_tab, appearance_tab, security_tab, system_tab = st.tabs(
    ["👤 Profile", "🎨 Appearance", "🔒 Security & 2FA", "⚙️ System & Admin"]
)

# ------------------------------------------------------------------
# TAB 1: USER PROFILE & PREFERENCES
# ------------------------------------------------------------------
with profile_tab:
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Username", db_username)
        c2.metric("Account Role", user_role.capitalize())
        c3.metric("2FA Status", "Active" if (totp_secret or user_email) else "Off")
        c4.metric("AI Prompts This Session", len(st.session_state.get("chat", [])) // 2)

    with st.container(border=True):
        st.subheader("Edit Profile Details")
        with st.form("profile_form"):
            new_email = st.text_input("Email Address", value=user_email or "", placeholder="you@example.com")
            new_region = st.text_input(
                "Preferred Seismic Region",
                value=preferred_region or "",
                placeholder="e.g., Japan, California, Indian Ocean",
            )
            new_bio = st.text_area(
                "Short Bio / Research Focus",
                value=user_bio or "",
                placeholder="Tell us about your interest in earthquake data...",
                height=90,
            )
            if st.form_submit_button("💾 Save Profile", type="primary"):
                if new_email.strip() and "@" not in new_email:
                    st.error("Please enter a valid email address.")
                else:
                    update_profile(conn, db_username, new_email, new_bio, new_region)
                    st.success("✅ Profile updated!")
                    st.rerun()

# ------------------------------------------------------------------
# TAB 2: SECURITY, 2FA & ACCOUNT DELETION
# ------------------------------------------------------------------
with security_tab:
    col_left, col_right = st.columns(2)

    with col_left:
        with st.container(border=True):
            st.subheader("🔑 Change Password")
            with st.form("change_pw_form", clear_on_submit=True):
                current_pw = st.text_input("Current password", type="password")
                new_pw = st.text_input("New password (8+ characters)", type="password")
                confirm_pw = st.text_input("Confirm new password", type="password")
                save_pw = st.form_submit_button("Update Password", type="primary", use_container_width=True)

            if save_pw:
                valid_current, _ = login_user(conn, db_username, current_pw)
                score, tips = check_password_strength(new_pw)
                if not valid_current:
                    st.error("Current password is incorrect.")
                elif new_pw != confirm_pw:
                    st.error("New passwords do not match.")
                elif score <= 2:
                    st.error("Password is too weak: " + ", ".join(tips))
                else:
                    ok, msg = update_password(conn, db_username, new_pw)
                    if ok:
                        st.success(f"✅ {msg}")
                    else:
                        st.error(msg)

    with col_right:
        with st.container(border=True):
            st.subheader("🛡️ Two-Step Verification (2FA)")
            st.info(f"**Current method:** {two_fa_status}")

            if totp_secret:
                with st.expander("📱 View / Re-link Authenticator QR Code"):
                    uri = pyotp.totp.TOTP(totp_secret).provisioning_uri(
                        name=db_username,
                        issuer_name="Earthquake Data App",
                    )
                    buf = io.BytesIO()
                    qrcode.make(uri).save(buf, format="PNG")
                    st.image(buf.getvalue(), width=180)
                    st.link_button("📲 Open in Authenticator App", uri)
                    st.code(totp_secret, language=None)

            new_2fa = st.radio(
                "Switch or Enable 2FA Method",
                ["Authenticator App (TOTP)", "Email Verification Code"],
                key="switch_2fa_radio",
            )
            switch_email = ""
            if new_2fa == "Email Verification Code":
                switch_email = st.text_input("Email for OTP codes", value=user_email or "", key="switch_2fa_email")

            if st.button("Update 2FA Method", use_container_width=True):
                if new_2fa == "Authenticator App (TOTP)":
                    new_secret = pyotp.random_base32()
                    update_2fa(conn, db_username, totp_secret=new_secret)
                    st.success("✅ Authenticator 2FA enabled! Expand above to scan your new QR code.")
                    st.rerun()
                else:
                    if "@" not in switch_email:
                        st.error("Please enter a valid email address.")
                    else:
                        update_2fa(conn, db_username, totp_secret=None, email=switch_email.strip())
                        st.success(f"✅ Switched to Email OTP ({switch_email.strip()}).")
                        st.rerun()

    st.write("")
    with st.container(border=True):
        st.subheader("⚠️ Danger Zone — Delete Account")
        st.warning("Permanently removes your user account from the database. This cannot be undone.")
        del_pw = st.text_input("Enter your password to confirm deletion", type="password", key="settings_del_pw")
        del_sure = st.checkbox("Yes, permanently delete my account", key="settings_del_check")

        if st.button("🗑️ Delete My Account", type="primary", disabled=not del_sure):
            ok, _ = login_user(conn, db_username, del_pw)
            if not ok:
                st.error("Incorrect password. Account was not deleted.")
            else:
                delete_user(conn, db_username)
                conn.close()
                log_out()
                st.rerun()

# ------------------------------------------------------------------
# TAB 3: DATA REFRESH & ADMIN PANEL
# ------------------------------------------------------------------
with system_tab:
    with st.container(border=True):
        st.subheader("🌍 USGS Earthquake Dataset Controls")
        try:
            rec_count = count_records(conn)
        except Exception:
            rec_count = 0

        m1, m2 = st.columns(2)
        m1.metric("Stored Earthquake Records", f"{rec_count:,}")
        m2.metric("Database File", DB_PATH.name)

        if st.button("🔄 Refresh Latest USGS Data"):
            with st.spinner("Downloading latest earthquake feed and updating database..."):
                subprocess.run([sys.executable, "fetch_data.py"], check=True)
                subprocess.run([sys.executable, "load_data.py"], check=True)
            st.success("✅ Database refreshed with the latest USGS records!")
            st.rerun()

    if user_role == "admin":
        st.write("")
        with st.container(border=True):
            st.subheader("👑 Admin Panel — Registered Users")
            all_rows = get_all_users(conn)
            if all_rows:
                users_df = pd.DataFrame(
                    [r[:6] for r in all_rows],
                    columns=["ID", "Username", "Password Hash", "Role", "TOTP Secret", "Email"],
                )
                users_df["2FA"] = users_df.apply(
                    lambda r: "Authenticator" if r["TOTP Secret"] else ("Email" if r["Email"] else "None"),
                    axis=1,
                )
                st.dataframe(
                    users_df[["ID", "Username", "Role", "2FA", "Email"]],
                    use_container_width=True,
                    hide_index=True,
                )

                st.markdown("#### Change User Role")
                r1, r2, r3 = st.columns([2, 1.5, 1], vertical_alignment="bottom")
                with r1:
                    target_username = st.selectbox("Select user", users_df["Username"].tolist())
                with r2:
                    assigned_role = st.selectbox("New role", ["user", "admin"])
                with r3:
                    if st.button("Update Role", use_container_width=True):
                        if target_username.lower() == db_username.lower() and assigned_role != "admin":
                            st.error("You cannot remove your own admin role.")
                        else:
                            update_role(conn, target_username, assigned_role)
                            st.success(f"Updated {target_username} to {assigned_role}.")
                            st.rerun()

conn.close()

with appearance_tab:
    with st.container(border=True):
        st.subheader("🎨 Background Appearance")
        st.caption("Choose from Light Mode (☀️) or Dark Mode (🌙) solid colours and gradients.")

        style_type = st.radio(
            "Background Type",
            ["Solid Colour", "Gradient Colour"],
            horizontal=True,
            key="theme_style_type",
        )

        if style_type == "Solid Colour":
            choice_name = st.selectbox("Select Solid Colour", list(SOLID_THEMES.keys()))
            chosen_theme = SOLID_THEMES[choice_name]
        else:
            choice_name = st.selectbox("Select Gradient Preset", list(GRADIENT_THEMES.keys()))
            chosen_theme = GRADIENT_THEMES[choice_name]

        preview_bg = chosen_theme["bg"] or "#f8fafc"
        preview_text = "#0f172a" if chosen_theme["mode"] in ("light", "auto") else "#f8fafc"

        st.markdown(
            f"""
            <div style="
                height: 75px;
                border-radius: 12px;
                background: {preview_bg};
                border: 1px solid rgba(128, 128, 128, 0.3);
                display: flex;
                align-items: center;
                justify-content: center;
                font-weight: 600;
                color: {preview_text};
                margin-bottom: 12px;
            ">
                Preview: {choice_name}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("✨ Apply Theme", type="primary"):
            st.session_state["theme_config"] = chosen_theme
            st.rerun()


