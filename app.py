import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="APIx Dashboard",
    page_icon="✈️",
    layout="wide"
)

# Dashboard title
st.title("✈️ Airfare Price Index (APIx)")
st.write("Real-Time Airfare Price Monitoring System")

st.divider()

# Sidebar
st.sidebar.title("Dashboard Filters")

st.sidebar.selectbox(
    "Select Route",
    ["All Routes", "HYD-DEL", "HYD-BLR", "HYD-MUM"]
)

# KPI section
col1, col2, col3, col4 = st.columns(4)

col1.metric("Overall APIx", "120.5", "+5.2%")
col2.metric("Average Airfare", "₹4,650")
col3.metric("Routes Monitored", "3")
col4.metric("Data Sources", "4")

st.divider()

# Sample chart data
data = pd.DataFrame({
    "Route": ["HYD-DEL", "HYD-BLR", "HYD-MUM"],
    "Average Fare": [4800, 3400, 4200],
    "Route Index": [125, 113, 118]
})

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Route-wise Average Airfare")

    fig = px.bar(
        data,
        x="Route",
        y="Average Fare",
        color="Route"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Route-wise Price Index")

    fig = px.bar(
        data,
        x="Route",
        y="Route Index",
        color="Route"
    )

    fig.add_hline(y=100, line_dash="dash")

    st.plotly_chart(fig, use_container_width=True)

# Information
st.subheader("Project Objective")
# Period selection
period = st.selectbox(
    "Select Time Period",
    ["Day", "Week", "Month"]
)

# Convert date column
df["date"] = pd.to_datetime(df["date"])

# Group data based on selected period
if period == "Day":
    df["period"] = df["date"].dt.strftime("%Y-%m-%d")

elif period == "Week":
    df["period"] = (
        df["date"].dt.to_period("W").apply(lambda x: str(x.start_time.date()))
    )

elif period == "Month":
    df["period"] = df["date"].dt.strftime("%Y-%m")

# Display period-wise average airfare
period_data = (
    df.groupby("period")["average_fare"]
    .mean()
    .reset_index()
)

st.subheader(f"{period}-wise Average Airfare")
st.dataframe(period_data, use_container_width=True)

st.line_chart(
    period_data.set_index("period")["average_fare"]
)

