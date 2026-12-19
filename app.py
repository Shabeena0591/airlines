```python
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import date, timedelta

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="APIx Dashboard",
    page_icon="✈️",
    layout="wide"
)

# ---------------- SAMPLE DATA ----------------

# Generate demonstration data
np.random.seed(42)

routes = ["HYD-DEL", "HYD-BLR", "HYD-MUM"]
sources = ["Source 1", "Source 2", "Source 3", "Source 4"]

base_fares = {
    "HYD-DEL": 3800,
    "HYD-BLR": 2900,
    "HYD-MUM": 3400
}

records = []

for day in range(90):
    current_date = date.today() - timedelta(days=89-day)

    for route in routes:
        for source in sources:
            fare = base_fares[route] + np.random.randint(-400, 600)

            records.append({
                "date": current_date,
                "route": route,
                "source": source,
                "average_fare": fare
            })

df = pd.DataFrame(records)
df["date"] = pd.to_datetime(df["date"])

# ---------------- DASHBOARD TITLE ----------------

st.title("✈️ Airfare Price Index (APIx)")
st.caption("Airfare Price Monitoring Dashboard")

st.info("Demonstration dashboard using sample airfare data.")

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.title("Dashboard Filters")

period = st.sidebar.selectbox(
    "Select Period",
    ["Day", "Week", "Month"]
)

selected_route = st.sidebar.selectbox(
    "Select Route",
    ["All Routes"] + routes
)

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(df["date"].min().date(), df["date"].max().date())
)

# Validate date range
if len(date_range) != 2:
    st.warning("Please select both start and end dates.")
    st.stop()

start_date, end_date = date_range

filtered_df = df[
    (df["date"].dt.date >= start_date) &
    (df["date"].dt.date <= end_date)
].copy()

if selected_route != "All Routes":
    filtered_df = filtered_df[
        filtered_df["route"] == selected_route
    ]

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# ---------------- PERIOD CALCULATION ----------------

if period == "Day":
    filtered_df["Period"] = filtered_df["date"].dt.floor("D")

elif period == "Week":
    filtered_df["Period"] = (
        filtered_df["date"].dt.to_period("W").dt.start_time
    )

else:
    filtered_df["Period"] = (
        filtered_df["date"].dt.to_period("M").dt.start_time
    )

# Calculate average fare for each route and period
period_data = (
    filtered_df.groupby(["Period", "route"])["average_fare"]
    .mean()
    .reset_index()
)

# Calculate base fare for each route
base_data = (
    period_data.sort_values("Period")
    .groupby("route")["average_fare"]
    .first()
)

# Calculate route-wise APIx
period_data["Base Fare"] = period_data["route"].map(base_data)

period_data["Route Index"] = (
    period_data["average_fare"] /
    period_data["Base Fare"] * 100
)

# Calculate overall APIx using equal route weights
overall_data = (
    period_data.groupby("Period")["Route Index"]
    .mean()
    .reset_index(name="APIx")
)

# ---------------- KPI SECTION ----------------

latest_period = overall_data["Period"].max()

latest_data = period_data[
    period_data["Period"] == latest_period
]

current_apix = overall_data.loc[
    overall_data["Period"] == latest_period, "APIx"
].iloc[0]

average_fare = latest_data["average_fare"].mean()

route_count = filtered_df["route"].nunique()
source_count = filtered_df["source"].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Overall APIx",
    f"{current_apix:.2f}"
)

col2.metric(
    "Average Airfare",
    f"₹{average_fare:,.0f}"
)

col3.metric(
    "Routes Monitored",
    route_count
)

col4.metric(
    "Data Sources",
    source_count
)

st.divider()

# ---------------- APIx TREND ----------------

st.subheader(f"{period}-wise APIx Trend")

fig = px.line(
    overall_data,
    x="Period",
    y="APIx",
    markers=True,
    title=f"{period}-wise Airfare Price Index"
)

fig.add_hline(
    y=100,
    line_dash="dash",
    annotation_text="Base Index = 100"
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- ROUTE CHARTS ----------------

left, right = st.columns(2)

with left:
    st.subheader("Route-wise Average Airfare")

    fare_chart = px.bar(
        latest_data,
        x="route",
        y="average_fare",
        color="route",
        labels={
            "route": "Route",
            "average_fare": "Average Fare (₹)"
        }
    )

    st.plotly_chart(
        fare_chart,
        use_container_width=True
    )

with right:
    st.subheader("Route-wise Price Index")

    index_chart = px.bar(
        latest_data,
        x="route",
        y="Route Index",
        color="route",
        labels={
            "route": "Route",
            "Route Index": "APIx"
        }
    )

    index_chart.add_hline(
        y=100,
        line_dash="dash"
    )

    st.plotly_chart(
        index_chart,
        use_container_width=True
    )

# ---------------- DATA TABLE ----------------

st.subheader("Airfare Data Summary")

st.dataframe(
    period_data,
    use_container_width=True
)

# ---------------- DOWNLOAD REPORT ----------------

csv = period_data.to_csv(index=False)

st.download_button(
    label="Download APIx Report",
    data=csv,
    file_name="APIx_Report.csv",
    mime="text/csv"
)
```
