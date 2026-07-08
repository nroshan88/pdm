import pandas as pd

from sklearn.ensemble import IsolationForest

from groq import Groq

from config import (
    AI_CONFIG,
    GROQ_API_KEY
)

# =====================================================
# Groq
# =====================================================

groq_client = Groq(
    api_key=GROQ_API_KEY
)

# =====================================================
# Isolation Forest (AI Signal Only)
# =====================================================

model = IsolationForest(

    contamination=AI_CONFIG["contamination"],

    random_state=42
)

# =====================================================
# Analyze Assets
# =====================================================

def analyze_assets(df):

    if df.empty:

        return {

            "data": df,

            "anomalies": pd.DataFrame(),

            "summary": {

                "assets": 0,

                "avg_temp": 0,

                "critical_assets": 0,

                "anomalies": 0,

                "health": 100

            }

        }

    df = df.copy()

    # -----------------------------------------
    # Feature Matrix
    # -----------------------------------------

    features = df[
        [
            "temperature",
            "vibration",
            "dust_level"
        ]
    ]

    # -----------------------------------------
    # Isolation Forest
    # -----------------------------------------

    predictions = model.fit_predict(features)

    scores = model.decision_function(features)

    df["if_prediction"] = predictions

    # Higher = more abnormal
    df["anomaly_score"] = -scores

    # Dashboard label only
    df["anomaly"] = df["if_prediction"].map({

        1: "Normal",

        -1: "Anomaly"

    })

    anomalies = df[

        df["if_prediction"] == -1

    ].copy()

    # -----------------------------------------
    # Dashboard Summary
    # -----------------------------------------

    summary = {

        "assets":

            df["machine_id"].nunique(),

        "avg_temp":

            round(
                df["temperature"].mean(),
                1
            ),

        "critical_assets":

            anomalies["machine_id"].nunique(),

        "anomalies":

            len(anomalies),

        # Temporary overall fleet health
        "health":

            round(

                max(

                    0,

                    100 -

                    anomalies["machine_id"].nunique() * 4

                ),

                1

            )

    }

    return {

        "data": df,

        "anomalies": anomalies,

        "summary": summary

    }

# =====================================================
# Groq Explanation
# =====================================================

def explain(row):

    prompt = f"""
You are an Industrial Reliability Engineer.

Machine:
{row['machine_id']}

Temperature:
{row['temperature']:.2f} °C

Vibration:
{row['vibration']:.2f}

Dust:
{row['dust_level']:.2f}

Health Score:
{row.get('health_score','N/A')}

Risk:
{row.get('risk_level','Unknown')}

Failure Confidence:
{row.get('failure_confidence','N/A')}%

Provide your response using exactly these headings:

### Root Cause

### Failure Assessment

### Recommended Maintenance

Maximum 120 words.
"""

    try:

        response = groq_client.chat.completions.create(

            model="llama-3.1-8b-instant",

            temperature=0.2,

            max_tokens=250,

            messages=[

                {

                    "role": "user",

                    "content": prompt

                }

            ]

        )

        return response.choices[0].message.content

    except Exception:

        return (
            "LLM analysis currently unavailable."
        )