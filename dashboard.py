
import streamlit as st
import pandas as pd
import requests

from streamlit_autorefresh import st_autorefresh

# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="Smart Environment Monitor",
    page_icon="🌱",
    layout="wide"
)

st.title("🌱 Smart Environment Monitor")
st.caption("ESP32 + Random Forest AI + ThingSpeak")

# Refresh dashboard every 20 seconds
st_autorefresh(
    interval=20000,
    key="dashboard_refresh"
)

# ==================================
# THINGSPEAK CONFIGURATION
# ==================================

CHANNEL_ID = st.secrets["THINGSPEAK_CHANNEL_ID"]
READ_API_KEY = st.secrets["THINGSPEAK_READ_API_KEY"]

URL = (
    f"https://api.thingspeak.com/channels/"
    f"{CHANNEL_ID}/feeds.json"
)

# ==================================
# GET CLOUD DATA
# ==================================

@st.cache_data(ttl=15)
def get_data():

    response = requests.get(
        URL,
        params={
            "api_key": READ_API_KEY,
            "results": 100
        },
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    feeds = data.get("feeds", [])

    if not feeds:
        return pd.DataFrame()

    df = pd.DataFrame(feeds)

    df["created_at"] = pd.to_datetime(
        df["created_at"],
        errors="coerce",
        utc=True
    )

    fields = [f"field{i}" for i in range(1, 9)]

    for column in fields:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    df = df.dropna(subset=["created_at"])

    return df.sort_values("created_at")


# ==================================
# DISPLAY DATA
# ==================================

try:

    df = get_data()

    if df.empty:

        st.warning(
            "No ThingSpeak data available yet. "
            "Check that live_ai.py is running."
        )

        st.stop()

    latest = df.iloc[-1]

    # AI prediction mapping
    prediction_codes = {
        1: "Normal",
        2: "Low Light",
        3: "High Temperature"
    }

    prediction_value = latest["field7"]

    if pd.notna(prediction_value):
        prediction = prediction_codes.get(
            int(prediction_value),
            "Unknown"
        )
    else:
        prediction = "Unknown"

    confidence = latest["field8"]

    # ==================================
    # LAST UPDATE
    # ==================================

    st.caption(
        "Latest cloud update: "
        + latest["created_at"].strftime(
            "%Y-%m-%d %H:%M:%S UTC"
        )
    )

    st.divider()

    # ==================================
    # AI STATUS
    # ==================================

    st.subheader("🤖 AI Environmental Analysis")

    if prediction == "Normal":
        st.success(f"Environment status: {prediction}")

    elif prediction == "Low Light":
        st.warning(f"Environment status: {prediction}")

    elif prediction == "High Temperature":
        st.error(f"Environment status: {prediction}")

    else:
        st.info("Waiting for valid AI prediction")

    if pd.notna(confidence):
        st.metric(
            "AI Confidence",
            f"{confidence:.2f}%"
        )

    st.divider()

    # ==================================
    # SENSOR METRICS
    # ==================================

    st.subheader("📡 Live Sensor Readings")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "🌡️ Temperature",
        f"{latest['field1']:.1f} °C"
        if pd.notna(latest["field1"]) else "N/A"
    )

    col2.metric(
        "💧 Humidity",
        f"{latest['field2']:.1f}%"
        if pd.notna(latest["field2"]) else "N/A"
    )

    col3.metric(
        "☀️ Light Intensity",
        f"{latest['field3']:.0f}"
        if pd.notna(latest["field3"]) else "N/A"
    )

    st.divider()

    # ==================================
    # HISTORICAL CHARTS
    # ==================================

    st.subheader("📈 Historical Sensor Data")

    chart_data = df.set_index("created_at")

    chart_options = {
        "Temperature": "field1",
        "Humidity": "field2",
        "Light Intensity": "field3",
        "AI Confidence": "field8"
    }

    for name, field in chart_options.items():

        st.markdown(f"**{name}**")

        if chart_data[field].notna().any():
            st.line_chart(
                chart_data[field].dropna()
            )
        else:
            st.info(f"No {name} data available.")

    st.divider()

    # ==================================
    # RAW SENSOR DIAGNOSTICS
    # ==================================

    st.subheader("🔍 Raw Sensor Diagnostics")

    diagnostic_columns = st.columns(3)

    diagnostics = [
        ("Sound Raw", "field4"),
        ("Flame Raw", "field5"),
        ("Vibration Raw", "field6")
    ]

    for col, (name, field) in zip(
        diagnostic_columns,
        diagnostics
    ):

        value = latest[field]

        col.metric(
            name,
            int(value) if pd.notna(value) else "N/A"
        )

    st.caption(
        "Raw diagnostic readings only. "
        "These sensors have not all been verified."
    )

    st.divider()

    st.subheader("📋 Recent Cloud Records")

    display_columns = [
        "created_at",
        "field1",
        "field2",
        "field3",
        "field7",
        "field8"
    ]

    recent = df[display_columns].tail(10).copy()

    recent = recent.rename(columns={
        "created_at": "Time",
        "field1": "Temperature",
        "field2": "Humidity",
        "field3": "Light",
        "field7": "AI Code",
        "field8": "Confidence"
    })

    st.dataframe(
        recent,
        use_container_width=True,
        hide_index=True
    )

except requests.RequestException as error:

    st.error(f"ThingSpeak connection error: {error}")

except Exception as error:

    st.error(f"Dashboard error: {error}")
