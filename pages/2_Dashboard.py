"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

import plotly.express as px
import streamlit as st
import ast
import pandas as pd

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", page_icon="📈", layout="wide")
require_login()

st.title("📈 Earthquake Analytics Dashboard")

conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# Sidebar controls
st.sidebar.header("Dashboard Filters")
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (category)", text_columns)
value = st.sidebar.selectbox("Measure (numeric)", number_columns)

choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Filter {category}", choices, default=choices[:10] if len(choices) > 10 else choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# 1. Styled KPI Metric Cards
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Records", f"{len(df):,}")
c2.metric(f"Average {value}", f"{df[value].mean():.2f}")
c3.metric(f"Highest {value}", f"{df[value].max():.2f}")
c4.metric(f"Lowest {value}", f"{df[value].min():.2f}")

st.divider()

# 2. Organized Visual Tabs
tab1, tab2, tab3 = st.tabs(["📊 Category Breakdown", "📈 Distributions & Trends", "🗺️ Geographic Map"])

with tab1:
    left, right = st.columns(2)

    with left:
        counts_df = df[category].value_counts().reset_index()
        counts_df.columns = [category, "Count"]
        fig_count = px.bar(
            counts_df.head(15),
            x="Count",
            y=category,
            orientation="h",
            title=f"Top Records per {category}",
            color="Count",
            color_continuous_scale="Sunsetdark",
            text_auto=True,
        )
        fig_count.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
        st.plotly_chart(fig_count, use_container_width=True)

    with right:
        avg_df = df.groupby(category, as_index=False)[value].mean().sort_values(value, ascending=False).head(15)
        fig_avg = px.bar(
            avg_df,
            x=category,
            y=value,
            title=f"Average {value} by {category}",
            color=value,
            color_continuous_scale="Tealgrn",
            text_auto=".2f",
        )
        st.plotly_chart(fig_avg, use_container_width=True)

with tab2:
    col_a, col_b = st.columns(2)

    with col_a:
        fig_hist = px.histogram(
            df,
            x=value,
            nbins=25,
            marginal="box",
            title=f"Distribution of {value}",
            color_discrete_sequence=["#ff70a6"],
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with col_b:
        if len(number_columns) >= 2:
            second_num = next((c for c in number_columns if c != value), value)
            fig_scatter = px.scatter(
                df,
                x=value,
                y=second_num,
                color=category,
                title=f"{value} vs. {second_num}",
                opacity=0.75,
            )
            st.plotly_chart(fig_scatter, use_container_width=True)
        else:
            fig_line = px.area(
                df.reset_index(drop=True),
                y=value,
                title=f"Trend of {value} Across Records",
                color_discrete_sequence=["#00b4d8"],
            )
            st.plotly_chart(fig_line, use_container_width=True)



with tab3:
    if "coordinates" in df.columns:
        def parse_coords(val):
            if pd.isna(val):
                return pd.Series([None, None])
            try:
                # Handles list/tuple strings like "[-122.4, 37.7, 10.5]"
                parts = ast.literal_eval(str(val)) if isinstance(val, str) else val
                if isinstance(parts, (list, tuple)) and len(parts) >= 2:
                    # GeoJSON order: [longitude, latitude, depth]
                    return pd.Series([float(parts[1]), float(parts[0])])
            except (ValueError, SyntaxError):
                # Fallback for plain comma-separated strings like "-122.4, 37.7"
                pieces = [p.strip() for p in str(val).strip("[]()").split(",")]
                if len(pieces) >= 2:
                    return pd.Series([float(pieces[1]), float(pieces[0])])
            return pd.Series([None, None])

        map_df = df.copy()
        map_df[["latitude", "longitude"]] = map_df["coordinates"].apply(parse_coords)
        map_df = map_df.dropna(subset=["latitude", "longitude"])

        if not map_df.empty:
            fig_map = px.scatter_geo(
                map_df,
                lat="latitude",
                lon="longitude",
                color=value,
                size=map_df[value].clip(lower=0.1),
                hover_name=category,
                color_continuous_scale="Turbo",
                projection="natural earth",
                title=f"🌍Global Earthquake Map colored by {value}",
            )

            fig_map.update_geos(
                showocean=True,
                oceancolor="#0b1d3a",      # Deep navy blue ocean
                showland=True,
                landcolor="#1f2d3d",       # Dark slate-teal continents
                showlakes=True,
                lakecolor="#0b1d3a",       # Match ocean color
                showcountries=True,
                countrycolor="#4a6b82",    # Subtle steel-blue country borders
                showcoastlines=True,
                coastlinecolor="#64dfdf",  # Glowing cyan coastlines
                bgcolor="rgba(0,0,0,0)",   # Transparent outer background
            )

            fig_map.update_traces(
                marker=dict(
                    opacity=0.85,
                    line=dict(width=0.8, color="white"),  # Crisp white ring around each dot
                )
            )

            fig_map.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=45, b=0),
                height=550,
            )
            st.plotly_chart(fig_map, use_container_width=True)
        else:
            st.warning("Could not extract valid coordinates from the 'coordinates' column.")
    else:
        st.info("No 'coordinates' column found in this table.")
