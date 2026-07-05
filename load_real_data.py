import pandas as pd
import numpy as np
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
from datetime import datetime, timedelta
import random

print("Generating realistic sensor data...")

# Generate realistic time-series data
np.random.seed(42)
dates = pd.date_range(end=datetime.utcnow(), periods=200, freq='5min')

data = []
for i in range(200):
    base_temp = 45 + np.sin(i/20) * 8
    data.append({
        "time": dates[i],
        "machine_id": "machine_01",
        "temperature": base_temp + np.random.normal(0, 3),
        "dust_level": 35 + np.random.normal(0, 12),
        "vibration": 0.8 + np.random.normal(0, 0.4),
        "humidity": 55 + np.random.normal(0, 8)
    })

df = pd.DataFrame(data)
print(f"Generated {len(df)} realistic records")

# InfluxDB
client = InfluxDBClient(url="http://localhost:8086", token="XFsRc-pGVl_9zuoLTMRb0mSZWdf4C7B-qipCkrXZMx593dcjYygudh-iM7QddLE_1LAqfDqSoRz8l0-kPlex1g==", org="pdm")
write_api = client.write_api(write_options=SYNCHRONOUS)

for _, row in df.iterrows():
    point = Point("sensor_data") \
        .tag("machine_id", row["machine_id"]) \
        .field("temperature", float(row["temperature"])) \
        .field("dust_level", float(row["dust_level"])) \
        .field("vibration", float(row["vibration"])) \
        .field("humidity", float(row["humidity"])) \
        .time(row["time"])
    
    write_api.write(bucket="sensors", org="pdm", record=point)

print("✅ Realistic dataset uploaded successfully!")
write_api.close()
client.close()