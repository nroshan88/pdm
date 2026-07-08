import numpy as np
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

    # =====================================================
    # Feature Engineering
    # =====================================================

    df = rolling_features(df)

    df = calculate_z_score(df)

    df = ewma_trend(df)

    # =====================================================
    # Isolation Forest
    # =====================================================

    features = df[
        [
            "temperature",
            "dust_level",
            "vibration"
        ]
    ]

    model = IsolationForest(

        contamination=AI_CONFIG["contamination"],

        random_state=42

    )

    df["if_prediction"] = model.fit_predict(features)

    # =====================================================
    # Isolation Forest Score
    # =====================================================

    if_scores = -model.decision_function(features)

    if_scores = (

        (if_scores - if_scores.min())

        /

        (if_scores.max() - if_scores.min() + 0.0001)

    ) * 100

    df["if_score"] = if_scores

    # =====================================================
    # EWMA Deviation
    # =====================================================

    df["ewma_score"] = (

        abs(

            df["temperature"]

            -

            df["ewma_temp"]

        )

    )

    df["ewma_score"] = (

        df["ewma_score"]

        /

        (

            df["ewma_score"].max()

            +

            0.0001

        )

    ) * 100

    # =====================================================
    # Z Score
    # =====================================================

    df["z_score"] = (

        df["z_score"]

        /

        (

            df["z_score"].max()

            +

            0.0001

        )

    ) * 100

    # =====================================================
    # Combined AI Anomaly Score
    # =====================================================

    df["anomaly_score"] = (

        df["if_score"] * 0.50 +

        df["z_score"] * 0.30 +

        df["ewma_score"] * 0.20

    )

    df["anomaly_score"] = df["anomaly_score"].clip(

        0,

        100

    )

    # =====================================================
    # Binary Decision
    # =====================================================

    df["anomaly"] = np.where(

        df["anomaly_score"] >= 60,

        "⚠️ ANOMALY",

        "Normal"

    )

    anomalies = df[

        df["anomaly_score"] >= 60

    ].copy()

    # =====================================================
    # Dashboard Summary
    # =====================================================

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

        "health":

            round(

                max(

                    0,

                    100 - len(anomalies)

                ),

                1

            )

    }

    return {

        "data": df,

        "anomalies": anomalies,

        "summary": summary

    }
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
##### Rolling statistics helper function#######


def rolling_features(df):

    df = df.copy()

    for sensor in [

        "temperature",

        "vibration",

        "dust_level"

    ]:

        df[f"{sensor}_mean"] = (

            df.groupby("machine_id")[sensor]

            .transform(

                lambda x:

                x.rolling(

                    10,

                    min_periods=1

                ).mean()

            )

        )

        df[f"{sensor}_std"] = (

            df.groupby("machine_id")[sensor]

            .transform(

                lambda x:

                x.rolling(

                    10,

                    min_periods=1

                ).std()

            )

            .fillna(0)

        )

    return df

### Zscore helper function

def calculate_z_score(df):

    df = df.copy()

    score = np.zeros(len(df))

    for sensor in [

        "temperature",

        "vibration",

        "dust_level"

    ]:

        z = (df[sensor]-df[f"{sensor}_mean"])/(df[f"{sensor}_std"]+ 0.0001)

        score += np.abs(z)

    df["z_score"] = score / 3

    return df


#### EWMA helper function

def ewma_trend(df):

    df = df.copy()

    df["ewma_temp"] = (

        df.groupby("machine_id")["temperature"]

        .transform(

            lambda x:

            x.ewm(

                span=10

            ).mean()

        )

    )

    return df