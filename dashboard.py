import streamlit as st
import plotly.express as px
import pandas as pd

from config import APP_NAME, APP_VERSION
from ui import apply_theme, page_header, footer
from influx_service import get_sensor_data
from ai_service import analyze_assets, explain
from decision_engine import DecisionEngine
from rules_engine import RulesEngine
from alert_service import AlertService


decision_engine = DecisionEngine()

rules_engine = RulesEngine()

alert_service = AlertService()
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



latest_assets = (

    df

    .sort_values("time")

    .groupby("machine_id")

    .tail(1)

    .reset_index(drop=True)

)
decision_results=[]

for _,row in latest_assets.iterrows():

    history = (
        df[
            df.machine_id == row.machine_id
        ]
        .sort_values("time")
        .tail(10)
    )

    decision=decision_engine.evaluate(

        row,

        row["if_prediction"],

        history

    )

    decision=rules_engine.evaluate(decision)

    alert=alert_service.process(decision)

    decision_results.append({

        **decision,

        **alert

    })

decision_df=pd.DataFrame(decision_results)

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

        (decision_df["risk_level"]=="Critical").sum()

    )

with k4:

    st.metric(

        "Anomalies",

        (
        decision_df["risk_level"]
        !="Healthy"
        ).sum()

    )

with k5:

    st.metric(

        "Health",

        f"{round(decision_df.health_score.mean(),1)}%"
        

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

summary_table["Incidents"] = (
    summary_table["Incidents"]
    .fillna(0)
    .astype(int)
)

# ==========================================================
# AI Health Score from Decision Engine
# ==========================================================
summary_table = summary_table.reset_index()

summary_table["machine_id"] = summary_table["asset"].map(
    {v: k for k, v in ASSET_NAMES.items()}
)

summary_table = summary_table.merge(
    decision_df[
        [
            "machine_id",
            "health_score",
            "risk_level"
        ]
    ],
    on="machine_id",
    how="left"
)

summary_table = summary_table.rename(columns={
    "Avg_Temperature": "Temperature",
    "Avg_Dust": "Dust",
    "Avg_Vibration": "Vibration",
    "health_score": "Health Score",
    "risk_level": "Status"
})

display_summary = summary_table[
    [
        "asset",
        "Temperature",
        "Dust",
        "Vibration",
        "Incidents",
        "Health Score",
        "Status"
    ]
]

st.dataframe(
    display_summary,
    use_container_width=True,
    hide_index=True
)



st.divider()


# ==========================================================
# AI Incident Center
# ==========================================================

st.subheader("🚨 AI Incident Center")

if decision_df.empty:

    st.success("No active machine incidents.")

else:

    st.error(
        f"{summary['anomalies']} anomalies detected across {summary['critical_assets']} assets."
    )
    healthy = (decision_df["risk_level"] == "Healthy").sum()

    monitor = (decision_df["risk_level"] == "Monitor").sum()

    warning = (decision_df["risk_level"] == "Warning").sum()

    critical = (decision_df["risk_level"] == "Critical").sum()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.success(f"🟢 Healthy\n\n{healthy}")

    with c2:
        st.warning(f"🟡 Monitor\n\n{monitor}")

    with c3:
        st.warning(f"🟠 Warning\n\n{warning}")

    with c4:
        st.error(f"🔴 Critical\n\n{critical}")

    # Friendly asset names
    incidents = decision_df.copy()

    incidents["Machine"] = incidents["machine_id"].apply(
        lambda x: ASSET_NAMES.get(x, x)
    )

    risk_icons = {
        "Healthy": "🟢 Healthy",
        "Monitor": "🟡 Monitor",
        "Warning": "🟠 Warning",
        "Critical": "🔴 Critical"
    }

    incidents["Risk Level"] = incidents["risk_level"].map(
        risk_icons
    )

fleet = decision_df.merge(

    latest_assets[

        [

            "machine_id",

            "temperature",

            "vibration",

            "dust_level"

        ]

    ],

    on="machine_id"

)

fleet = fleet[

    [

        "machine_id",

        "health_score",

        "risk_level",

        "failure_probability",

        "trend",

        "recommended_action",

        "notification"

    ]

].sort_values(

    "failure_probability",

    ascending=False

)

fleet.columns = [

    "Machine",

    "Health Score",

    "Risk",

    "Failure Probability",

    "Trend",

    "Recommended Action",

    "Notification"

]

st.dataframe(

    fleet,

    use_container_width=True,

    hide_index=True

)
st.divider()
# ==========================================================
# AI Maintenance Copilot
# ==========================================================

st.subheader("🤖 AI Maintenance Copilot")

# Show only machines that actually need attention
copilot_df = decision_df[
    decision_df["risk_level"].isin(["Monitor", "Warning", "Critical"])
].copy()

# Highest risk first
risk_order={

    "Critical":4,

    "Warning":3,

    "Monitor":2,

    "Healthy":1

}

copilot_df["priority"] = copilot_df["risk_level"].map(risk_order)

copilot_df = copilot_df.sort_values(
    ["priority", "failure_probability"],
    ascending=[False, False]
)

if copilot_df.empty:

    st.success("✅ All monitored assets are operating normally.")

else:

    latest_lookup = latest_assets.set_index("machine_id")

    for _, decision in copilot_df.iterrows():

        machine = decision["machine_id"]

        row = latest_lookup.loc[machine]

        asset = ASSET_NAMES.get(machine, machine)

        with st.expander(

            f"{decision['risk_level']} • {asset}"

        ):

            left, right = st.columns([1, 3])

            with left:

                st.metric(
                    "Health",
                    f"{decision['health_score']:.1f}%"
                )

                st.metric(
                    "Failure Risk",
                    f"{decision['failure_probability']:.1f}%"
                )

                st.metric(
                    "Trend",
                    decision["trend"]
                )

            with right:

                st.info(
                    f"**Recommended Action:**\n\n{decision['recommended_action']}"
                )

                st.caption(
                    f"Notification: {decision['notification']}"
                )

                # Only call the LLM when needed
                if decision["requires_llm"]:

                    llm_row = row.to_dict()

                    llm_row.update(decision.to_dict())

                    st.markdown(explain(llm_row))

                else:

                    st.success(
                        "Machine is stable. Continue monitoring."
                    )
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

st.subheader("📜 Alert History")

history=pd.DataFrame(

alert_service.get_history()

)

history = history[[
    "timestamp",
    "machine_id",
    "risk_level",
    "failure_probability",
    "priority",
    "notification",
    "reason"
]]

history.columns=[
    "Time",
    "Machine",
    "Risk",
    "Failure %",
    "Priority",
    "Notification",
    "Reason"
]


if not history.empty:

    st.dataframe(

        history,

        use_container_width=True,

        hide_index=True

    )

# ==========================================================
# Footer
# ==========================================================

footer()