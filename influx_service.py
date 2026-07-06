import pandas as pd
from influxdb_client import InfluxDBClient

from config import (
    INFLUX_URL,
    INFLUX_TOKEN,
    INFLUX_ORG,
    INFLUX_BUCKET
)

_client = None


def get_client():
    """Create a singleton InfluxDB client."""

    global _client

    if _client is None:

        _client = InfluxDBClient(
            url=INFLUX_URL,
            token=INFLUX_TOKEN,
            org=INFLUX_ORG
        )

    return _client


def get_sensor_data(hours=24):

    query = f'''
from(bucket: "{INFLUX_BUCKET}")
|> range(start: -{hours}h)
|> filter(fn: (r) => r["_measurement"] == "sensor_data")
'''

    client = get_client()

    tables = client.query_api().query(query)

    rows = []

    for table in tables:

        for record in table.records:

            rows.append({

                "time": record.get_time(),

                "machine_id": record.values.get("machine_id"),

                "field": record.get_field(),

                "value": record.get_value()

            })

    if not rows:

        return pd.DataFrame()

    df = pd.DataFrame(rows)

    df = df.pivot_table(

        index=["time", "machine_id"],

        columns="field",

        values="value"

    ).reset_index()

    df = df.sort_values("time")

    df = df.ffill()

    return df