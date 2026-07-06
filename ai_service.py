from sklearn.ensemble import IsolationForest
from groq import Groq

from config import GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)


# ===========================================================
# AI Analysis
# ===========================================================

def analyze_assets(df):

    anomalies = df.iloc[0:0].copy()

    summary = {

        "assets": 0,

        "critical_assets": 0,

        "anomalies": 0,

        "health": 100,

        "avg_temp": 0

    }

    if df.empty:

        return {

            "data": df,

            "anomalies": anomalies,

            "summary": summary

        }

    features = df[

        [

            "temperature",

            "dust_level",

            "vibration"

        ]

    ]

    model = IsolationForest(

        contamination=0.15,

        random_state=42

    )

    df["anomaly"] = model.fit_predict(features)

    df["anomaly"] = df["anomaly"].map({

        1: "Normal",

        -1: "⚠️ ANOMALY"

    })

    anomalies = df[

        df["anomaly"] == "⚠️ ANOMALY"

    ]

    assets = df.machine_id.nunique()

    critical = anomalies.machine_id.nunique()

    health = round(

        (

            (assets - critical)

            / assets

        ) * 100

    ) if assets else 100

    summary = {

        "assets": assets,

        "critical_assets": critical,

        "anomalies": len(anomalies),

        "health": health,

        "avg_temp": round(

            df.temperature.mean(),

            1

        )

    }

    return {

        "data": df,

        "anomalies": anomalies,

        "summary": summary

    }


# ===========================================================
# LLM
# ===========================================================

def explain(row):

    prompt = f"""

Analyze this industrial anomaly.

Machine

{row.machine_id}

Temperature

{row.temperature:.2f}

Dust

{row.dust_level:.2f}

Vibration

{row.vibration:.3f}

Respond using

Root Cause

Risk Level

Recommended Action

"""

    try:

        response = client.chat.completions.create(

            model="llama-3.1-8b-instant",

            temperature=0.3,

            max_tokens=350,

            messages=[

                {

                    "role": "user",

                    "content": prompt

                }

            ]

        )

        return response.choices[0].message.content

    except Exception:

        return "AI explanation unavailable."