"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data Explorer", page_icon="📊", layout="wide")
require_login()

st.title("📊 Earthquake Data Explorer")
st.caption("Search, filter by magnitude, sort columns, and download filtered records.")

conn = connect_database()

try:
    df = get_all_records(conn)
    total_count = count_records(conn)
    available_columns = get_columns(conn)
except Exception:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()

if df.empty:
    st.info("No records found in the database.")
    conn.close()
    st.stop()

# ------------------------------------------------------------------
# FILTER & SORT CONTROL CARD
# ------------------------------------------------------------------
with st.container(border=True):
    c1, c2, c3, c4 = st.columns([1.2, 2, 1.2, 0.8], vertical_alignment="bottom")

    with c1:
        search_column = st.selectbox("Search in column", available_columns)
    with c2:
        search_text = st.text_input("Search keyword", placeholder="Type to filter rows...")
    with c3:
        sort_column = st.selectbox("Sort by", df.columns, index=list(df.columns).index("mag") if "mag" in df.columns else 0)
    with c4:
        largest_first = st.toggle("Largest first", value=True)

    # Apply text search first
    if search_text.strip():
        df = search_records(conn, search_column, search_text.strip())

    # Apply magnitude range slider safely (only if matching rows exist and low < high)
    if "mag" in df.columns and not df["mag"].dropna().empty:
        low, high = float(df["mag"].min()), float(df["mag"].max())
        if low < high:
            chosen = st.slider(
                "Magnitude (`mag`) range",
                min_value=low,
                max_value=high,
                value=(low, high),
                step=0.1,
            )
            df = df[df["mag"].between(*chosen)]

# Apply sorting
df = df.sort_values(sort_column, ascending=not largest_first)

# ------------------------------------------------------------------
# KPI SUMMARY BAR & CSV EXPORT
# ------------------------------------------------------------------
m1, m2, m3, m4 = st.columns([1, 1, 1, 1.2], vertical_alignment="center")
m1.metric("Matching Rows", f"{len(df):,}", f"of {total_count:,} total")

if "mag" in df.columns and not df["mag"].dropna().empty:
    m2.metric("Average Magnitude", f"{df['mag'].mean():.2f}")
    m3.metric("Max Magnitude", f"{df['mag'].max():.2f}")
else:
    m2.metric("Columns", len(df.columns))
    m3.metric("Filtered", f"{len(df):,}")

with m4:
    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered CSV",
        data=csv_data,
        file_name="filtered_earthquakes.csv",
        mime="text/csv",
        use_container_width=True,
    )

# ------------------------------------------------------------------
# FULL-WIDTH DATA TABLE
# ------------------------------------------------------------------
st.dataframe(df, use_container_width=True, hide_index=True, height=500)

conn.close()
