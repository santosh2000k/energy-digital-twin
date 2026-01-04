import streamlit as st
import plotly.express as px
import numpy as np
import pandas as pd

from db_utils import load_table

st.set_page_config(
    page_title="Energy Digital Twin Dashboard",
    page_icon="⚡",
    layout="wide"
)

with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.title("⚡ Energy Usage Digital Twin — Residential Analytics")

df = load_table()

# ---------- Handle Empty DB ----------
if df.empty:
    st.warning("No data found yet — waiting for Spark streaming batches…")
    st.stop()

df = df.sort_values("ts")

# ---------- Sidebar Filters ----------
device_list = sorted(df["device_id"].unique())

selected_device = st.sidebar.selectbox(
    "Select Appliance",
    ["All"] + device_list
)

selected_room = st.sidebar.selectbox(
    "Select Room",
    ["All"] + sorted(df["room"].unique())
)

selected_anomaly = st.sidebar.selectbox(
    "Filter Anomalies",
    ["All", "Normal", "Standby Leakage", "Peak Overload"]
)

if selected_device != "All":
    df = df[df["device_id"] == selected_device]

if selected_room != "All":
    df = df[df["room"] == selected_room]

if selected_anomaly != "All":
    df = df[df["rule_anomaly"] == selected_anomaly]

refresh = st.sidebar.button("🔄 Refresh Data")

# ---------- KPI CARDS ----------
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", len(df))
col2.metric("Active Devices", df.device_id.nunique())
col3.metric("Avg Power (W)", round(df.power_watts.mean(), 2))
col4.metric("ML Anomaly Events", int((df.ml_anomaly == 1).sum()))

# ---------- POWER TREND ----------
st.markdown("### 📈 Power Consumption Trend")

trend_fig = px.line(
    df,
    x="ts",
    y="power_watts",
    color="device_id",
    markers=False,
    title="Appliance Power Trend (Live Streaming)"
)

st.plotly_chart(trend_fig, use_container_width=True)

# ---------- ENERGY SPLIT ----------
st.markdown("### 🔌 Appliance Usage Distribution")

pie_fig = px.pie(
    df,
    values="kwh",
    names="appliance_type",
    title="Energy Split by Appliance (kWh)"
)

st.plotly_chart(pie_fig, use_container_width=True)

# ---------- ANOMALY TIMELINE ----------
st.markdown("### 🚨 Anomaly Monitoring")

anom_df = df[df["rule_anomaly"] != "Normal"]

if anom_df.empty:
    st.success("No anomalies detected recently 🎉")
else:
    alert_fig = px.scatter(
        anom_df,
        x="ts",
        y="power_watts",
        color="rule_anomaly",
        symbol="rule_anomaly",
        size="power_watts",
        hover_data=["device_id", "appliance_type", "room"],
        title="Anomaly Timeline (Rule Engine + ML Flags)"
    )

    st.plotly_chart(alert_fig, use_container_width=True)

    st.dataframe(
        anom_df[[
            "ts", "device_id", "appliance_type", "room",
            "power_watts", "kwh",
            "rule_anomaly", "ml_anomaly",
            "recommendation"
        ]],
        use_container_width=True
    )

# ---------- COST INSIGHTS ----------
st.markdown("### 💡 Cost-Saving Recommendations")

rec_df = df[df["recommendation"] != "Optimal usage"]

if rec_df.empty:
    st.success("Energy usage is optimal 👍")
else:
    for _, r in rec_df.tail(10).iterrows():
        st.info(
            f"**{r['device_id']} — {r['appliance_type']} ({r['room']})**\n\n"
            f"⚠ {r['rule_anomaly']}\n\n"
            f"🤖 ML Flag: `{r['ml_anomaly']}`\n\n"
            f"💡 _{r['recommendation']}_"
        )
