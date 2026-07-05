from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
from datetime import datetime
import time
import random

# InfluxDB Config - Updated for initial setup
url = "http://localhost:8086"
token = "XFsRc-pGVl_9zuoLTMRb0mSZWdf4C7B-qipCkrXZMx593dcjYygudh-iM7QddLE_1LAqfDqSoRz8l0-kPlex1g=="   # Try this         # This is the password we set
org = "pdm"
bucket = "sensors"

# Create client with proper auth
client = InfluxDBClient(url=url, token=token, org=org, debug=False)
write_api = client.write_api(write_options=SYNCHRONOUS)

def write_sensor_data(machine_id="machine_01"):
    point = Point("sensor_data") \
        .tag("machine_id", machine_id) \
        .field("temperature", round(40 + random.uniform(5, 25), 2)) \
        .field("dust_level", round(20 + random.uniform(10, 50), 2)) \
        .field("vibration", round(0.2 + random.uniform(0.1, 1.5), 3)) \
        .field("humidity", round(40 + random.uniform(10, 30), 1)) \
        .time(datetime.utcnow())
    
    try:
        write_api.write(bucket=bucket, org=org, record=point)
        print(f"✓ Written data for {machine_id} at {datetime.now().strftime('%H:%M:%S')}")
    except Exception as e:
        print(f"✗ Error writing data: {e}")

if __name__ == "__main__":
    print("Starting sensor data simulation...")
    try:
        for i in range(10):   # Reduced to 10 for testing
            write_sensor_data()
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        write_api.close()
        client.close()