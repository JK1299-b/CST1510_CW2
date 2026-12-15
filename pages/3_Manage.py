"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""


import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login

st.set_page_config(page_title="Manage Data", page_icon="⚙️", layout="wide")
require_login()

st.title("⚙️ Manage Earthquake Records")
st.caption("Add new records, update existing fields, or remove entries from the database.")

conn = connect_database()
df = get_all_records(conn)

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()

# Quick summary bar at the top
m1, m2, m3 = st.columns(3)
m1.metric("Total Records", f"{len(df):,}")
m2.metric("Columns", len(get_columns(conn)))
m3.metric("Latest row_id", int(df["row_id"].max()) if "row_id" in df.columns else len(df))

st.divider()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

add_tab, edit_tab, delete_tab = st.tabs(["➕ Add a Row", "✏️ Edit a Value", "🗑️ Delete a Row"])

# ------------------------------------------------------------------
# TAB 1: ADD A ROW (2-Column Grid Form)
# ------------------------------------------------------------------
with add_tab:
    with st.container(border=True):
        st.subheader("New Record Details")
        with st.form("add_form", clear_on_submit=True):
            values = {}
            col_left, col_right = st.columns(2)

            for idx, column in enumerate(columns):
                target_col = col_left if idx % 2 == 0 else col_right
                with target_col:
                    if is_number[column]:
                        values[column] = st.number_input(column, value=0.0)
                    else:
                        values[column] = st.text_input(column, placeholder=f"Enter {column}...")

            st.write("")
            if st.form_submit_button("➕ Add Record", type="primary", use_container_width=True):
                add_record(conn, values)
                st.success("✅ New row added successfully!")
                st.rerun()

# ------------------------------------------------------------------
# TAB 2: EDIT A VALUE (With Live Row Preview)
# ------------------------------------------------------------------
with edit_tab:
    with st.container(border=True):
        st.subheader("Update an Existing Field")
        c1, c2 = st.columns([1, 2])

        with c1:
            row_id = st.number_input("Select row_id", min_value=1, step=1, key="edit_id")
            column = st.selectbox("Column to change", columns, key="edit_col")

        # Show current value and matching row preview so user doesn't guess
        matching_row = df[df["row_id"] == int(row_id)] if "row_id" in df.columns else pd.DataFrame()

        with c2:
            if not matching_row.empty:
                current_val = matching_row.iloc[0][column]
                st.info(f"**Current `{column}` value:** `{current_val}`")
                if is_number[column]:
                    default_num = float(current_val) if pd.notna(current_val) else 0.0
                    new_value = st.number_input("New value", value=default_num, key="edit_number")
                else:
                    default_str = str(current_val) if pd.notna(current_val) else ""
                    new_value = st.text_input("New value", value=default_str, key="edit_text")
            else:
                st.warning(f"No row found with row_id = {int(row_id)}.")
                new_value = None

        if st.button("💾 Save Changes", type="primary", disabled=matching_row.empty):
            if update_record(conn, int(row_id), column, new_value):
                st.success(f"✅ Row {int(row_id)} updated!")
                st.rerun()
            else:
                st.error("Could not update that row.")

        if not matching_row.empty:
            st.caption("Selected Row Preview:")
            st.dataframe(matching_row, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------
# TAB 3: DELETE A ROW (With Confirmation Preview Card)
# ------------------------------------------------------------------
with delete_tab:
    with st.container(border=True):
        st.subheader("Remove a Record")
        delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")

        del_row = df[df["row_id"] == int(delete_id)] if "row_id" in df.columns else pd.DataFrame()

        if not del_row.empty:
            st.warning("⚠️ You are about to permanently delete this record:")
            st.dataframe(del_row, use_container_width=True, hide_index=True)
        else:
            st.info(f"No row found with row_id = {int(delete_id)}.")

        sure = st.checkbox("Yes, permanently delete this row", disabled=del_row.empty)
        if st.button("🗑️ Delete Row", type="primary", disabled=(not sure or del_row.empty)):
            if delete_record(conn, int(delete_id)):
                st.success(f"🗑️ Row {int(delete_id)} deleted.")
                st.rerun()
            else:
                st.error("No row has that id.")

# ------------------------------------------------------------------
# LIVE TABLE PREVIEW AT THE BOTTOM
# ------------------------------------------------------------------
with st.expander("📋 View Current Database Records", expanded=False):
    st.dataframe(df.tail(25), use_container_width=True, hide_index=True)

conn.close()
