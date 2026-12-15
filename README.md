<div align="center">

# 🌍 Earthquake Data App

**An interactive Streamlit web application for exploring, visualizing, managing, and querying global USGS earthquake data with 2FA security and AI insights.**

[![Python](https://shields.io)](https://python.org)
[![Streamlit](https://shields.io)](https://streamlit.io)

</div>

---

## About

The **Earthquake Data App** transforms raw seismic feed data from the **United States Geological Survey (USGS)** into an accessible, interactive analytics platform. Built for researchers, students, and analysts, it enables users to filter seismic events by magnitude and location, visualize geographic hotspots and statistical trends, manage database records, and ask natural-language questions powered by an AI assistant.

## Features

- **Secure Authentication & 2FA** – Registration with a real-time password strength meter, `bcrypt`-hashed passwords, and Time-Based One-Time Password (**TOTP**) two-step verification via QR code (`pyotp` & `qrcode`).
- **SQLite Database & Full CRUD** – Persistent local storage (`DATA/app.db`) powered by parameterised SQL queries for safe insertion, updates, and deletion.
- **Data Explorer (`1_Data.py`)** – Keyword search across columns, dynamic magnitude range slider, multi-column sorting, KPI summary metrics, and one-click filtered CSV export.
- **Interactive Analytics Dashboard (`2_Dashboard.py`)** – Multi-tab visualizations featuring Plotly Express bar charts, distribution histograms with box plots, and a global earthquake map parsed from coordinate data.
- **Record Management (`3_Manage.py`)** – Tabbed interface to add, edit, or delete earthquake records with live row previews before modifying data.
- **AI Data Assistant (`4_Ask_AI.py`)** – Conversational chat interface powered by **Groq** (`openai/gpt-oss-120b`) / **OpenAI** with starter prompts and dataset summary grounding.
- **Automated Data Pipeline** – `fetch_data.py` and `load_data.py` automatically download, clean, and load external USGS earthquake records into SQLite.

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11+ |
| Web App | Streamlit |
| Database | SQLite (`sqlite3`) |
| Security & 2FA | `bcrypt`, `pyotp`, `qrcode`, Streamlit Secrets |
| Data & Visualization | `pandas`, `plotly`, `matplotlib`, `requests` |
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
```

*(Alternatively, set `AI_API_KEY` as an environment variable.)*

## Usage

1. **Register & Set Up 2FA:** Open the **Advanced → Register** tab on the home page, create a strong password, and scan the generated QR code with Google or Microsoft Authenticator.
2. **Log In:** Sign in with your username, password, and 6-digit authenticator code.
3. **Explore Data:** Open **Data** to search, filter by magnitude, sort records, and download filtered CSVs.
4. **Analyze Trends:** Open **Dashboard** to inspect category counts, magnitude distributions, and the interactive global map.
5. **Manage Records:** Open **Manage** to add new entries, update fields, or delete rows with live row previews.
6. **Ask AI:** Open **Ask AI** (or use the floating `✨` button) to ask natural-language questions about the earthquake dataset.

## Project Structure

```text
CST1510_CW2/
├── Main.py                  # Streamlit entry point (home, navigation cards, login & 2FA)
├── pages/
│   ├── 1_Data.py            # Search, filter, sort, and CSV export
│   ├── 2_Dashboard.py       # Interactive Plotly charts and global earthquake map
│   ├── 3_Manage.py          # CRUD operations (add, edit, delete rows)
│   └── 4_Ask_AI.py          # AI chat assistant grounded in dataset summaries
├── app_model/
│   ├── __init__.py
│   ├── ai.py                # AI client setup and dataset summary builder
│   ├── db.py                # SQLite database connection helper
│   ├── records.py           # Parameterised CRUD functions for earthquake records
│   ├── schema.py            # Database table definitions (users & records)
│   ├── session.py           # Session state login/logout and page protection
│   └── users.py             # User registration, bcrypt hashing, and user queries
├── DATA/
│   ├── app.db               # SQLite database (users and earthquake records)
│   ├── raw.csv              # Downloaded earthquake dataset
│   └── users.txt            # Legacy user store
├── tests/
│   └── tests_project.py     # Automated unit tests
├── .streamlit/
│   └── secrets.toml         # API keys (ignored by Git)
├── auth.py                  # CLI authentication module
├── fetch_data.py            # Fetches raw earthquake data from USGS
├── load_data.py             # Cleans and loads raw.csv into DATA/app.db
├── requirements.txt         # Python dependencies
├── .gitignore
└── README.md
```

## Security

- **Password Hashing:** Passwords are salted and hashed using **bcrypt**; plain-text passwords are never stored.
- **Two-Factor Authentication (2FA):** New accounts generate a unique Base32 TOTP secret (`pyotp`) verified via a 6-digit authenticator code at login.
- **SQL Injection Protection:** All database queries in `app_model/records.py` and `app_model/users.py` use **parameterised queries** (`?` placeholders).
- **Secret Management:** API keys are stored in `.streamlit/secrets.toml`, which is excluded via `.gitignore`.
- **Route Protection:** Protected pages call `require_login()` to verify `st.session_state` before displaying data.

## Running Tests

Run the unit test suite from the project root directory:

```bash
pytest
```

## Author

**Jocelyn Kakorozya** · M01153752 · [GitHub]https://github.com/JK1299-b/CST1510_CW2  
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [USGS Earthquake Hazards Program API](https://usgs.gov)
- **Libraries:** [Streamlit](https://streamlit.io), [pandas](https://pydata.org), [Requests](https://readthedocs.io), [Plotly](https://plotly.com), [bcrypt](https://pypi.org), [PyOTP](https://github.io), [qrcode](https://pypi.org), [OpenAI Python SDK](https://github.com), [pytest](https://pytest.org)
- **Generative AI:** Used for code debugging, UI layout refinement, and documentation drafting.
