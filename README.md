<div align="center">

# 🌍 Earthquake Data App

**An interactive Streamlit web application for exploring, visualizing, managing, and querying global USGS earthquake data with 2FA security and AI insights.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Demo Video]([https://link-to-video](https://drive.google.com/file/d/16v-VQAP5Vaq8kv0D8eFGjXzDh_iqm10I/view?usp=sharing)) 

🚀 **[Live Deployed App](https://cst1510cw2-earthquake-data-app-m01153752.streamlit.app/)**

<img src="docs/screenshot-dashboard.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

The **Earthquake Data App** transforms raw seismic feed data from the **United States Geological Survey (USGS)** into an accessible, interactive analytics platform. Built for researchers, students, and analysts, it enables users to filter seismic events by magnitude and location, visualize geographic hotspots and statistical trends, manage database records, and ask natural-language questions powered by an AI assistant.

## Features

- **Secure Authentication & Dual 2FA** – Registration with a real-time password strength meter, bcrypt-hashed passwords, and two-step verification via either **Authenticator App TOTP** (pyotp & qrcode) or **Email Verification Code** (smtplib), plus 2FA-verified password recovery.
- **SQLite Database & Full CRUD** – Persistent local storage (`DATA/app.db`) powered by parameterised SQL queries for safe insertion, updates, and deletion.
- **Data Explorer (`1_Data.py`)** – Keyword search across columns, dynamic magnitude range slider, multi-column sorting, KPI summary metrics, and one-click filtered CSV export.
- **Interactive Analytics Dashboard (`2_Dashboard.py`)** – Multi-tab visualizations featuring Plotly Express bar charts, distribution histograms with box plots, and a global earthquake map parsed from coordinate data.
- **Record Management (`3_Manage.py`)** – Tabbed interface to add, edit, or delete earthquake records with live row previews before modifying data.
- **AI Data Assistant (`4_Ask_AI.py`)** – Conversational chat interface powered by **Groq** (`openai/gpt-oss-120b`) / **OpenAI** with starter prompts and dataset summary grounding.
- **Profile, Appearance & Admin Hub** (5_Profile_Settings.py) – Editable user profile, Light/Dark solid and gradient theme switcher, 2FA management, account deletion, and an Admin Panel for viewing users and managing roles.
- **Automated Data Pipeline** – `fetch_data.py` and `load_data.py` automatically download, clean, and load external USGS earthquake records into SQLite.

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11+ |
| Web App | Streamlit |
| Database | SQLite (`sqlite3`) |
| Security & 2FA | `bcrypt`, `pyotp`, `qrcode`, Streamlit Secrets |
| Data & | `pandas`, `requests` |
| Visualization | `plotly` |
| AI Integration | Groq API / OpenAI SDK (`openai`) |
| Testing | `pytest` |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

```bash
git clone https://github.com
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download USGS earthquake data into DATA/raw.csv
python load_data.py                # clean and load records into DATA/app.db
streamlit run Main.py
```

### Configuration

API keys are stored locally in `.streamlit/secrets.toml`. **Never commit this file.**

```toml
AI_API_KEY = "your-groq-or-openai-key-here"
SMTP_EMAIL = "your-email@gmail.com"
SMTP_PASSWORD = "your-16-char-app-password"

```

(Alternatively, copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and fill in your keys.)

## Usage

1. **Register & Set Up 2FA:** Open the **Advanced → Register** tab on the home page, create a strong password, and scan the generated QR code with Google or Microsoft Authenticator.
2. **Log In:** Sign in with your username, password, and 6-digit authenticator code.
3. **Explore Data:** Open **Data** to search, filter by magnitude, sort records, and download filtered CSVs.
4. **Analyze Trends:** Open **Dashboard** to inspect category counts, magnitude distributions, and the interactive global map.
5. **Manage Records:** Open **Manage** to add new entries, update fields, or delete rows with live row previews.
6. **Ask AI:** Open **Ask AI** (or use the floating `✨` button) to ask natural-language questions about the earthquake dataset.
7. **Customize & Admin:** Open **Profile & Settings** to edit your profile, switch Light/Dark gradient themes, update 2FA, or manage user roles (Admin).

<img src="docs/screenshot-login.png" alt="Login page" width="400"> <img src="docs/screenshot-chat.png" alt="Chat AI page" width="400">

## Project Structure

```text
CST1510_CW2/
├── Main.py                     # Streamlit entry point (login, dual 2FA, auto-seeding, navigation)
├── pages/
│   ├── 1_Data.py               # Search, filter, sort, and CSV export
│   ├── 2_Dashboard.py          # Interactive Plotly charts and global earthquake map
│   ├── 3_Manage.py             # CRUD operations (add, edit, delete rows)
│   ├── 4_Ask_AI.py             # AI chat assistant grounded in dataset summaries
│   └── 5_Profile_Settings.py   # Profile editor, theme switcher, 2FA, and admin panel
├── app_model/
│   ├── __init__.py
│   ├── ai.py                   # AI client setup and dataset summary builder
│   ├── db.py                   # SQLite database connection helper
│   ├── records.py              # Parameterised CRUD functions for earthquake records
│   ├── schema.py               # Database table definitions (users & earthquake records)
│   ├── session.py              # Session state login/logout, themes, and page protection
│   └── users.py                # User registration, bcrypt hashing, and profile/role queries
├── DATA/
│   ├── app.db                  # SQLite database (users and earthquake records)
│   ├── raw.csv                 # Downloaded earthquake dataset
│   └── users.txt               # Legacy user store
├── docs/
│   ├── screenshot-dashboard.png
│   ├── screenshot-login.png
│   └── screenshot-chat.png
├── tests/
│   └── test_project.py         # Automated pytest unit tests
├── .streamlit/
│   └── secrets.toml            # API & SMTP keys (ignored by Git)
├── auth.py                     # CLI authentication module
├── fetch_data.py               # Fetches raw earthquake data from USGS
├── load_data.py                # Cleans and loads raw.csv into DATA/app.db
├── requirements.txt            # Python dependencies
├── .gitignore
└── README.md
```

## Security

- **Password Hashing:** Passwords are salted and hashed using **bcrypt**; plain-text passwords are never stored.
- **Two-Factor Authentication (2FA):** New accounts generate a unique Base32 TOTP secret (`pyotp`) via an authenticator app or a 6-digit Email OTP dispatched over 'smtplib.SMTP_SSL'.
- **SQL Injection Protection:** All database queries in `app_model/records.py` and `app_model/users.py` use **parameterised queries** (`?` placeholders).
- **Secret Management:** API keys are stored in `.streamlit/secrets.toml`, which is excluded via `.gitignore`.
- **Route Protection:** Protected pages call `require_login()` to verify `st.session_state` before displaying data.

## Running Tests

Run the unit test suite from the project root directory:

```bash
pytest
```
## Deployment (optional)

To deploy on **Streamlit Community Cloud**:

1. Push the repository to GitHub.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) and select `main.py`.
3. Paste the contents of `secrets.toml` under *Settings → Secrets*.

*If you do not deploy, delete this section and the Live App link above.*

## Author

**Jocelyn Kakorozya** · M01153752 · [GitHub](https://github.com/JK1299-b/CST1510_CW2)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [USGS Earthquake Hazards Program API](https://usgs.gov)
- **Libraries:** [Streamlit](https://streamlit.io), [pandas](https://pydata.org), [Requests](https://readthedocs.io), [Plotly](https://plotly.com), [bcrypt](https://pypi.org), [PyOTP](https://github.io), [qrcode](https://pypi.org), [OpenAI Python SDK](https://github.com), [pytest](https://pytest.org)
- **Generative AI:** Used for code debugging, UI layout refinement, and documentation drafting.
