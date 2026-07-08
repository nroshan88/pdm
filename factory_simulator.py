import random
import time
from datetime import datetime

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

from config import (
    INFLUX_URL,
    INFLUX_TOKEN,
    INFLUX_ORG,
    INFLUX_BUCKET
)

from digital_twin import factory


# ==========================================================
# Machine Behaviour Profiles
# ==========================================================

PROFILES = {

    "Hydraulic Press":{

        "temp":46,

        "vibration":0.70,

        "dust":20,

        "humidity":54

    },

    "CNC Machine":{

        "temp":42,

        "vibration":0.45,

        "dust":18,

        "humidity":52

    },

    "Robotic Arm":{

        "temp":38,

        "vibration":0.25,

        "dust":10,

        "humidity":48

    },

    "Conveyor":{

        "temp":35,

        "vibration":0.90,

        "dust":28,

        "humidity":58

    },

    "Cooling Pump":{

        "temp":30,

        "vibration":0.40,

        "dust":12,

        "humidity":65

    },

    "Packaging":{

        "temp":33,

        "vibration":0.55,

        "dust":16,

        "humidity":50

    },

    "Industrial Fan":{

        "temp":29,

        "vibration":0.80,

        "dust":22,

        "humidity":57

    },

    "Air Compressor":{

        "temp":52,

        "vibration":1.10,

        "dust":18,

        "humidity":46

    }

}


# ==========================================================
# Helper
# ==========================================================

def get_profile(machine):

    for key in PROFILES:

        if key in machine:

            return PROFILES[key]

    return {

        "temp":40,

        "vibration":0.6,

        "dust":20,

        "humidity":55

    }


# ==========================================================
# Influx
# ==========================================================

client = InfluxDBClient(

    url=INFLUX_URL,

    token=INFLUX_TOKEN,

    org=INFLUX_ORG

)

write_api = client.write_api(

    write_options=SYNCHRONOUS

)


# ==========================================================
# Infinite Simulation
# ==========================================================

print("Velistra Digital Twin Started")

print("--------------------------------")

while True:

    print(datetime.now().strftime("%H:%M:%S"))

    for twin in factory:

        profile = get_profile(

            twin.machine_id

        )

        reading = twin.generate()

        # baseline behaviour
        reading["temperature"] += (

            profile["temp"] - 25 # earlier 45

        )

        reading["vibration"] += (

            profile["vibration"] - 0.60

        )

        reading["dust_level"] += (

            profile["dust"] - 5  # 22

        )

        reading["humidity"] += (

            profile["humidity"] - 15 # 55

        )

        point = (

            Point("sensor_data")

            .tag(

                "machine_id",

                reading["machine_id"]

            )

            .tag(

                "state",

                reading["state"]

            )

            .field(

                "temperature",

                float(reading["temperature"])

            )

            .field(

                "dust_level",

                float(reading["dust_level"])

            )

            .field(

                "vibration",

                float(reading["vibration"])

            )

            .field(

                "humidity",

                float(reading["humidity"])

            )

            .time(datetime.utcnow())

        )

        write_api.write(

            bucket=INFLUX_BUCKET,

            org=INFLUX_ORG,

            record=point

        )

        print(

            f"{reading['machine_id']:22}"

            f"{reading['state']:18}"

            f"T={reading['temperature']:5.1f}"

            f"  V={reading['vibration']:.2f}"

        )

    print()

    time.sleep(5)