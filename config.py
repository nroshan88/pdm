import os

# ==========================
# InfluxDB
# ==========================

INFLUX_URL = os.getenv(
    "INFLUX_URL",
    "http://localhost:8086"
)

INFLUX_TOKEN = os.getenv(
    "INFLUX_TOKEN",
    "XFsRc-pGVl_9zuoLTMRb0mSZWdf4C7B-qipCkrXZMx593dcjYygudh-iM7QddLE_1LAqfDqSoRz8l0-kPlex1g=="
)

INFLUX_ORG = "pdm"

INFLUX_BUCKET = "sensors"

# ==========================
# Groq
# ==========================

GROQ_API_KEY = os.getenv(
    "GROQ_API_KEY",
    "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"
)

# ==========================
# Dashboard
# ==========================

APP_NAME = "Velistra"

APP_VERSION = "v2.0"

COMPANY = "Velistra Technologies"