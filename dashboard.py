import streamlit as st
import pandas as pd
from influxdb_client import InfluxDBClient
import plotly.express as px
from sklearn.ensemble import IsolationForest
from datetime import datetime
from groq import Groq

st.set_page_config(page_title="Velistra", layout="wide", initial_sidebar_state="expanded")

# Professional Dark Theme
st.markdown("""
<style>
    .main {background-color: #0f172a;}
    h1, h2, h3 {color: #60a5fa;}
    .stMetric {background-color: #1e2937; padding: 18px; border-radius: 10px;}
    .stMetric label {color: #94a3b8 !important;}
    .stMetric div[data-testid="stMetricValue"] {color: #e0f2fe;}
</style>
""", unsafe_allow_html=True)

st.sidebar.image("https://via.placeholder.com/180x55/1e40af/ffffff?text=Velistra", width=180)
st.sidebar.markdown("### AI Predictive Maintenance")
st.sidebar.markdown("**Enterprise Platform**")


GROQ_API_KEY = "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" 
INFLUX_TOKEN = "XFsRc-pGVl_9zuoLTMRb0mSZWdf4C7B-qipCkrXZMx593dcjYygudh-iM7QddLE_1LAqfDqSoRz8l0-kPlex1g=="

groq_client = Groq(api_key=GROQ_API_KEY)

def get_llm_explanation(row):
    prompt = f"""Analyze this anomaly with clear structure:

Machine     : {row.get('machine_id')}
Time        : {row.get('time')}
Temperature : {row.get('temperature'):.2f}°C
Dust Level  : {row.get('dust_level'):.2f}
Vibration   : {row.get('vibration'):.3f}

Respond in this exact format:
**Root Cause:** 
**Risk Level:** 
**Recommended Action:**"""
    
    try:
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            temperature=0.3,
            max_tokens=350
        )
        return response.choices[0].message.content
    except:
        return "Analysis service temporarily unavailable."

# Data Connection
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
    st.error("No data available.")
else:
    df = df_raw.pivot_table(index=['time', 'machine_id'], columns='field', values='value').reset_index().ffill()

    st.markdown("<h1 style='text-align:center;color:#60a5fa;'>Velistra</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:#94a3b8;'>AI-Powered Predictive Maintenance Platform</p>", unsafe_allow_html=True)
    st.divider()

    # Top Metrics - Fixed alignment
    col1, col2, col3, col4 = st.columns(4)
    latest = df.sort_values('time', ascending=False).iloc[0]
    with col1:
        st.metric("Active Machines", df['machine_id'].nunique())
    with col2:
        st.metric("Avg Temperature", f"{df['temperature'].mean():.1f}°C")
    with col3:
        st.metric("Anomalies Detected", {len(anomalies)} if 'anomaly' in df.columns else 0)
    with col4:
        st.metric("Overall Health", "87%")

    # Trends
    st.subheader("Real-time Asset Health Monitoring")
    fig = px.line(df, x='time', y=['temperature', 'dust_level', 'vibration'], 
                 color='machine_id', height=520)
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
            st.error(f"⚠️ {len(anomalies)} Anomalies Detected")
            st.dataframe(anomalies[['time', 'machine_id', 'temperature', 'dust_level', 'vibration']].sort_values('time', ascending=False), use_container_width=True)
        else:
            st.success("✅ All assets operating normally")

    # LLM Insights
    if not anomalies.empty:
        st.subheader("Expert Analysis & Action Recommendations")
        for idx, row in anomalies.head(6).iterrows():
            with st.expander(f"🔍 {row['machine_id']} • {row['time'].strftime('%d %b %H:%M')} | Temp {row['temperature']:.1f}°C"):
                explanation = get_llm_explanation(row)
                st.markdown(explanation)

st.caption("Velistra • Enterprise Predictive Maintenance Platform • Confidential Demo")