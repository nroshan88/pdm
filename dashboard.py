import streamlit as st
import pandas as pd
from influxdb_client import InfluxDBClient
import plotly.express as px
from sklearn.ensemble import IsolationForest
from datetime import datetime
from groq import Groq

st.set_page_config(page_title="SmartPredict PDM", layout="wide", initial_sidebar_state="expanded")

# ====================== CONFIG ======================
st.sidebar.title("SmartPredict PDM")
st.sidebar.markdown("**AI-Powered Predictive Maintenance**")
GROQ_API_KEY = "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"   # ← CHANGE THIS
INFLUX_TOKEN = "XFsRc-pGVl_9zuoLTMRb0mSZWdf4C7B-qipCkrXZMx593dcjYygudh-iM7QddLE_1LAqfDqSoRz8l0-kPlex1g=="   # ← CHANGE THIS


# ====================== LLM ======================
groq_client = Groq(api_key=GROQ_API_KEY)

def get_llm_explanation(row):
    prompt = f"""Act as a senior maintenance engineer. Provide clear, actionable insights:

Machine: {row.get('machine_id')}
Temperature: {row.get('temperature'):.1f}°C
Dust Level: {row.get('dust_level'):.1f}
Vibration: {row.get('vibration'):.3f}

Explain possible cause and recommend immediate/next action."""
    
    try:
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            temperature=0.3,
            max_tokens=280
        )
        return response.choices[0].message.content
    except:
        return "LLM service temporarily unavailable."

# ====================== DATA ======================
@st.cache_resource
def get_client():
    return InfluxDBClient(url="http://localhost:8086", token=INFLUX_TOKEN, org="pdm")

client = get_client()
query_api = client.query_api()

def get_sensor_data(hours=24):
    query = f'from(bucket: "sensors") |> range(start: -{hours}h) |> filter(fn: (r) => r["_measurement"] == "sensor_data")'
    tables = query_api.query(query)
    records = []
    for table in tables:
        for record in table.records:
            records.append({
                "time": record.get_time(),
                "machine_id": record.values.get("machine_id"),
                "field": record.get_field(),
                "value": record.get_value()
            })
    return pd.DataFrame(records)

df_raw = get_sensor_data(hours=24)

if df_raw.empty:
    st.error("No data available. Please run data generation script first.")
else:
    df = df_raw.pivot_table(index=['time', 'machine_id'], columns='field', values='value').reset_index().ffill()

    # Header
    st.markdown("# SmartPredict - AI Predictive Maintenance")
    st.markdown("**Real-time monitoring & predictive insights for manufacturing units**")

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    latest = df.sort_values('time', ascending=False).iloc[0]
    with col1:
        st.metric("Machines Monitored", df['machine_id'].nunique())
    with col2:
        st.metric("Temperature", f"{latest['temperature']:.1f}°C")
    with col3:
        st.metric("Avg Dust Level", f"{df['dust_level'].mean():.1f}")
    with col4:
        st.metric("Last Update", datetime.now().strftime("%H:%M"))

    # Trends
    st.subheader("Sensor Trends")
    fig = px.line(df, x='time', y=['temperature', 'dust_level', 'vibration'], 
                 color='machine_id', title="Real-time Sensor Data", height=500)
    st.plotly_chart(fig, use_container_width=True)

    # Anomaly Detection
    st.subheader("AI Anomaly Detection")
    features = df[['temperature', 'dust_level', 'vibration']]
    if len(features) > 10:
        model = IsolationForest(contamination=0.15, random_state=42)
        df['anomaly'] = model.fit_predict(features)
        df['anomaly'] = df['anomaly'].map({1: "Normal", -1: "⚠️ ANOMALY"})
        
        anomalies = df[df['anomaly'] == "⚠️ ANOMALY"]
        
        if not anomalies.empty:
            st.error(f"⚠️ {len(anomalies)} Anomalies Detected Across Machines")
            st.dataframe(anomalies[['time', 'machine_id', 'temperature', 'dust_level', 'vibration']].sort_values('time', ascending=False))
        else:
            st.success("✅ All machines operating within normal parameters")

    # LLM Insights
    if not anomalies.empty:
        st.subheader("🧠 Expert Maintenance Recommendations")
        for idx, row in anomalies.head(4).iterrows():
            with st.expander(f"🔍 {row['machine_id']} - {row['time'].strftime('%d %b, %H:%M')}"):
                explanation = get_llm_explanation(row)
                st.write(explanation)

st.caption("Demo Version • Built for Sri City Manufacturing Units")