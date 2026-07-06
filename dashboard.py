import streamlit as st
import plotly.express as px

from config import APP_NAME, APP_VERSION
from ui import apply_theme, page_header, footer
from influx_service import get_sensor_data
from ai_service import analyze_assets, explain


# ==========================================================
# Page Configuration
# ==========================================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()


# ==========================================================
# Sidebar
# ==========================================================

st.sidebar.title("VELISTRA")

st.sidebar.caption(
    "Enterprise Industrial AI Platform"
)

st.sidebar.divider()

hours = st.sidebar.selectbox(

    "Time Window",

    [

        1,
        6,
        12,
        24,
        48

    ],

    index=3

)

st.sidebar.divider()

st.sidebar.markdown("### Platform Status")

st.sidebar.success("🟢 AI Engine Online")

st.sidebar.success("🟢 InfluxDB Connected")

st.sidebar.success("🟢 Groq Connected")

st.sidebar.divider()

st.sidebar.info(APP_VERSION)


# ==========================================================
# Load Sensor Data
# ==========================================================

with st.spinner("Loading industrial sensor data..."):

    df = get_sensor_data(hours)

if df.empty:

    st.error("No sensor data available.")

    st.stop()


# ==========================================================
# Machine Filter
# ==========================================================

machines = sorted(

    df.machine_id.unique()

)

selected_machine = st.sidebar.selectbox(

    "Asset",

    ["All Machines"] + machines

)

if selected_machine != "All Machines":

    df = df[

        df.machine_id == selected_machine

    ]


# ==========================================================
# AI Analysis
# ==========================================================

analysis = analyze_assets(df)

df = analysis["data"]

anomalies = analysis["anomalies"]

summary = analysis["summary"]


# ==========================================================
# Header
# ==========================================================

page_header()

st.divider()


# ==========================================================
# KPI Row
# ==========================================================

k1, k2, k3, k4, k5 = st.columns(5)

with k1:

    st.metric(

        "Assets",

        summary["assets"]

    )

with k2:

    st.metric(

        "Average Temp",

        f"{summary['avg_temp']} °C"

    )

with k3:

    st.metric(

        "Critical Assets",

        summary["critical_assets"]

    )

with k4:

    st.metric(

        "Anomalies",

        summary["anomalies"]

    )

with k5:

    st.metric(

        "Health",

        f"{summary['health']}%"

    )

st.divider()


# ==========================================================
# Trend Chart
# ==========================================================

st.subheader("Real-Time Asset Monitoring")

metric = st.selectbox(

    "Metric",

    [

        "temperature",

        "dust_level",

        "vibration"

    ]

)

fig = px.line(

    df,

    x="time",

    y=metric,

    color="machine_id",

    template="plotly_dark",

    height=520

)

fig.update_layout(

    paper_bgcolor="#080B12",

    plot_bgcolor="#080B12",

    font_color="white",

    legend_title="Machines",

    hovermode="x unified",

    margin=dict(

        l=20,

        r=20,

        t=40,

        b=20

    )

)

fig.update_traces(

    line=dict(

        width=3

    )

)

st.plotly_chart(

    fig,

    use_container_width=True

)

st.divider()
# ==========================================================
# Friendly Machine Names
# ==========================================================

ASSET_NAMES = {
    "machine_01": "CNC Machine 01",
    "machine_02": "Robotic Arm 02",
    "machine_03": "Hydraulic Press 03",
    "machine_04": "Conveyor Motor 04",
    "machine_05": "Assembly Robot 05",
    "machine_06": "Packaging Unit 06",
    "machine_07": "Cooling Pump 07",
    "machine_08": "Industrial Fan 08",
}

display_df = df.copy()

display_df["asset"] = display_df["machine_id"].apply(
    lambda x: ASSET_NAMES.get(x, x.replace("_", " ").title())
)

display_anomalies = anomalies.copy()

display_anomalies["asset"] = display_anomalies["machine_id"].apply(
    lambda x: ASSET_NAMES.get(x, x.replace("_", " ").title())
)

# ==========================================================
# Machine Health Summary
# ==========================================================

st.subheader("🏭 Machine Health Summary")

summary_table = display_df.groupby("asset").agg(

    Avg_Temperature=("temperature", "mean"),

    Avg_Dust=("dust_level", "mean"),

    Avg_Vibration=("vibration", "mean")

).round(2)

if not display_anomalies.empty:

    counts = display_anomalies.groupby("asset").size()

    summary_table["Incidents"] = counts

else:

    summary_table["Incidents"] = 0

summary_table["Incidents"] = summary_table["Incidents"].fillna(0).astype(int)

summary_table["Health Score"] = (
    100 - summary_table["Incidents"] * 5
).clip(lower=0)

def get_status(score):

    if score >= 95:
        return "🟢 Healthy"

    elif score >= 85:
        return "🟡 Monitor"

    elif score >= 70:
        return "🟠 Warning"

    return "🔴 Critical"

summary_table["Status"] = summary_table["Health Score"].apply(get_status)

st.dataframe(

    summary_table,

    use_container_width=True,

    height=330

)

st.divider()

# ==========================================================
# AI Incident Center
# ==========================================================

st.subheader("🚨 AI Incident Center")

if display_anomalies.empty:

    st.success("No incidents detected during the selected period.")

else:

    st.error(

        f"{summary['anomalies']} anomalies detected across {summary['critical_assets']} assets."

    )

    incidents = display_anomalies[

        [

            "time",

            "asset",

            "temperature",

            "dust_level",

            "vibration"

        ]

    ].sort_values(

        "time",

        ascending=False

    )

    incidents.columns = [

        "Timestamp",

        "Asset",

        "Temperature (°C)",

        "Dust",

        "Vibration"

    ]

    st.dataframe(

        incidents,

        use_container_width=True,

        height=320

    )

st.divider()

# ==========================================================
# AI Maintenance Copilot
# ==========================================================

st.subheader("🤖 AI Maintenance Copilot")

if display_anomalies.empty:

    st.info("No maintenance recommendations available.")

else:

    for _, row in display_anomalies.head(5).iterrows():

        asset = row["asset"]

        with st.expander(

            f"⚠ {asset}  |  {row['time'].strftime('%d %b %Y %H:%M')}"

        ):

            c1, c2 = st.columns([1, 3])

            with c1:

                st.metric(

                    "Temperature",

                    f"{row['temperature']:.1f} °C"

                )

                st.metric(

                    "Dust",

                    f"{row['dust_level']:.1f}"

                )

                st.metric(

                    "Vibration",

                    f"{row['vibration']:.3f}"

                )

            with c2:

                explanation = explain(row)

                st.markdown(explanation)

st.divider()

# ==========================================================
# Fleet Analytics
# ==========================================================

left, right = st.columns(2)

with left:

    st.subheader("🌡 Average Temperature")

    temp = display_df.groupby("asset")["temperature"].mean().reset_index()

    fig = px.bar(

        temp,

        x="asset",

        y="temperature",

        text_auto=".1f",

        template="plotly_dark",

        height=350

    )

    fig.update_layout(

        paper_bgcolor="#080B12",

        plot_bgcolor="#080B12",

        font_color="white",

        xaxis_title="",

        yaxis_title="°C"

    )

    st.plotly_chart(fig, use_container_width=True)

with right:

    st.subheader("📳 Average Vibration")

    vib = display_df.groupby("asset")["vibration"].mean().reset_index()

    fig = px.bar(

        vib,

        x="asset",

        y="vibration",

        text_auto=".2f",

        template="plotly_dark",

        height=350

    )

    fig.update_layout(

        paper_bgcolor="#080B12",

        plot_bgcolor="#080B12",

        font_color="white",

        xaxis_title="",

        yaxis_title="mm/s"

    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ==========================================================
# Footer
# ==========================================================

footer()