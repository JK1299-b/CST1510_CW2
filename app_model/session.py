"""
session.py - Week 11: remember who is logged in. (st.session_state survives page reruns.)
"""

import streamlit as st


def init_session():
    """Make sure the three login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""


def log_in(username, role):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""


def require_login():
    """Put this at the top of every page that needs a login. Logged out? The page stops here."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")


SOLID_THEMES = {
    "Default": {"bg": None, "mode": "auto"},
    # Light Mode Solid Colours
    "☀️ Pure Alabaster": {"bg": "#f8fafc", "mode": "light"},
    "☀️ Soft Sky": {"bg": "#e0f2fe", "mode": "light"},
    "☀️ Mint Mist": {"bg": "#dcfce7", "mode": "light"},
    "☀️ Warm Sand": {"bg": "#fef3c7", "mode": "light"},
    "☀️ Blush Petal": {"bg": "#fce7f3", "mode": "light"},
    # Dark Mode Solid Colours
    "🌙 Deep Charcoal": {"bg": "#111827", "mode": "dark"},
    "🌙 Midnight Navy": {"bg": "#0f172a", "mode": "dark"},
    "🌙 Dark Emerald": {"bg": "#064e3b", "mode": "dark"},
    "🌙 Deep Plum": {"bg": "#2e1065", "mode": "dark"},
    "🌙 Burgundy Night": {"bg": "#450a0a", "mode": "dark"},
}

GRADIENT_THEMES = {
    # Light Mode Gradients
    "☀️ Morning Sky": {"bg": "linear-gradient(135deg, #e0f2fe 0%, #bae6fd 50%, #f0f9ff 100%)", "mode": "light"},
    "☀️ Peach Sunrise": {"bg": "linear-gradient(135deg, #ffedd5 0%, #fbcfe8 50%, #fef3c7 100%)", "mode": "light"},
    "☀️ Spring Meadow": {"bg": "linear-gradient(135deg, #dcfce7 0%, #d1fae5 50%, #e0f2fe 100%)", "mode": "light"},
    "☀️ Cotton Candy": {"bg": "linear-gradient(135deg, #fce7f3 0%, #e9d5ff 50%, #dbeafe 100%)", "mode": "light"},
    # Dark Mode Gradients
    "🌙 Midnight Ocean": {"bg": "linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #0f172a 100%)", "mode": "dark"},
    "🌙 Volcanic Sunset": {"bg": "linear-gradient(135deg, #1f1118 0%, #7c2d12 50%, #4c0519 100%)", "mode": "dark"},
    "🌙 Aurora Teal": {"bg": "linear-gradient(135deg, #042f2e 0%, #115e59 50%, #0f172a 100%)", "mode": "dark"},
    "🌙 Royal Twilight": {"bg": "linear-gradient(135deg, #1e1b4b 0%, #581c87 50%, #0f172a 100%)", "mode": "dark"},
    "🌙 Rose Quartz": {"bg": "linear-gradient(135deg, #2a0a18 0%, #831843 50%, #1e1b4b 100%)", "mode": "dark"},
}

def apply_custom_theme():
    """Apply the selected light or dark theme across background, sidebar, cards, and inputs."""
    theme = st.session_state.get("theme_config")
    if not theme or not theme.get("bg"):
        return

    bg_value = theme["bg"]
    is_light = theme.get("mode") == "light"

    text_color = "#0f172a" if is_light else "#f8fafc"
    sidebar_bg = "rgba(255, 255, 255, 0.85)" if is_light else "rgba(15, 23, 42, 0.85)"
    card_bg = "rgba(255, 255, 255, 0.72)" if is_light else "rgba(30, 41, 59, 0.65)"
    input_bg = "#ffffff" if is_light else "#1e293b"
    border_col = "rgba(15, 23, 42, 0.15)" if is_light else "rgba(248, 250, 252, 0.18)"

    st.markdown(
        f"""
        <style>
        /* 1. Override Streamlit root theme variables */
        :root {{
            --background-color: {bg_value};
            --secondary-background-color: {input_bg};
            --text-color: {text_color};
        }}

        /* 2. Main app background */
        html, body, .stApp, [data-testid="stApp"], [data-testid="stAppViewContainer"] {{
            background: {bg_value} !important;
            background-attachment: fixed !important;
            color: {text_color} !important;
        }}
        [data-testid="stMain"], [data-testid="stMainBlockContainer"], [data-testid="stHeader"] {{
            background: transparent !important;
            background-color: transparent !important;
        }}

        /* 3. Sidebar & all inner sidebar wrappers */
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div,
        [data-testid="stSidebarContent"],
        [data-testid="stSidebarUserContent"] {{
            background: {sidebar_bg} !important;
            background-color: {sidebar_bg} !important;
            backdrop-filter: blur(12px);
        }}

        /* 4. Bordered containers / cards & expanders */
        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stExpander"] {{
            background-color: {card_bg} !important;
            border-color: {border_col} !important;
            border-radius: 12px !important;
        }}

        /* 5. Text inputs, text areas, selectboxes & dropdowns */
        [data-baseweb="input"] > div,
        [data-baseweb="textarea"] > div,
        [data-baseweb="select"] > div,
        [data-baseweb="popover"] ul {{
            background-color: {input_bg} !important;
            color: {text_color} !important;
            border-color: {border_col} !important;
        }}

        /* 6. Global text & icons */
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stAppViewContainer"] p,
        [data-testid="stAppViewContainer"] label,
        [data-testid="stAppViewContainer"] span,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] a {{
            color: {text_color} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
