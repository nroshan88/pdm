import numpy as np

from config import AI_CONFIG


class DecisionEngine:

    def __init__(self):

        self.persistence = {}

    # =====================================================
    # HEALTH SCORE
    # =====================================================

    def calculate_health_score(self, row):

        temp = row["temperature"]
        vib = row["vibration"]
        dust = row["dust_level"]

        temp_penalty = max(
            0,
            abs(temp - AI_CONFIG["ideal_temperature"])
            / AI_CONFIG["max_temperature"] * 100
        )

        vib_penalty = max(
            0,
            abs(vib - AI_CONFIG["ideal_vibration"])
            / AI_CONFIG["max_vibration"] * 100
        )

        dust_penalty = max(
            0,
            abs(dust - AI_CONFIG["ideal_dust"])
            / AI_CONFIG["max_dust"] * 100
        )

        health = 100 - (
            temp_penalty * 0.40 +
            vib_penalty * 0.40 +
            dust_penalty * 0.20
        )
        # Severe operating conditions

        if row["temperature"] > 70:

            health -= 15

        if row["temperature"] > 80:

            health -= 20

        if row["vibration"] > 1.5:

            health -= 20

        if row["vibration"] > 2.0:

            health -= 15

        if row["dust_level"] > 60:

            health -= 10

        if row["dust_level"] > 80:

            health -= 15

        health = max(0, min(100, health))
        return round(max(0, min(100, health)), 1)

    # =====================================================
    # TREND
    # =====================================================

    def calculate_trend(self, history_df):

        if len(history_df) < 5:
            return "Stable"

        temperatures = history_df["temperature"].astype(float).values

        slope = np.polyfit(

            np.arange(len(temperatures)),

            temperatures,

            1

        )[0]

        if slope > 0.30:
            return "Rapidly Increasing"

        elif slope > 0.10:
            return "Increasing"

        elif slope < -0.20:
            return "Recovering"

        return "Stable"

    # =====================================================
    # FAILURE probability
    # =====================================================

    def calculate_failure_probability(self, health, anomaly, anomaly_score, trend, row):

        """
        Estimate probability (%) of equipment failure in the near future
        using health, AI anomaly detection, trend and sensor thresholds.
        """

        probability = 100 - health

# ---------------------------------------------
# AI Anomaly Score Contribution
# ---------------------------------------------

        if anomaly_score >= 80:

            probability += 20

        elif anomaly_score >= 60:

            probability += 15

        elif anomaly_score >= 40:

            probability += 8

        elif anomaly_score >= 20:

            probability += 3

# Extra confidence if Isolation Forest also agrees
        if anomaly == -1:

            probability += 5

        # Trend contribution
        if trend == "Increasing":
            probability += 10

        elif trend == "Rapidly Increasing":
            probability += 20

        elif trend == "Recovering":
            probability -= 5

        # High operating temperature
        if row["temperature"] >= 70:
            probability += 10

        elif row["temperature"] >= 60:
            probability += 5

        # High vibration
        if row["vibration"] >= 1.5:
            probability += 10

        elif row["vibration"] >= 1.0:
            probability += 5

        # Excessive dust
        if row["dust_level"] >= 70:
            probability += 5

        elif row["dust_level"] >= 50:
            probability += 2

        probability = max(
            0,
            min(100, probability)
        )

        return round(probability, 1)

    # =====================================================
    # RISK LEVEL
    # =====================================================

    def calculate_risk(

            self,

            health,

            probability

    ):

        if health < 60 or probability >= 80:
            return "Critical"

        elif health < 75 or probability >= 50:
            return "Warning"

        elif health < 90 or probability >= 20:
            return "Monitor"

        return "Healthy"

    # =====================================================
    # Priority
    # =====================================================

    def calculate_priority(self, risk):

        if risk == "Critical":
            return "P1"

        elif risk == "Warning":
            return "P2"

        elif risk == "Monitor":
            return "P3"

        return "P4"
    # =====================================================
    # PERSISTENCE
    # =====================================================

    def check_persistence(

        self,
        machine,
        anomaly

    ):

        if machine not in self.persistence:

            self.persistence[machine] = 0

        if anomaly == -1:

            self.persistence[machine] += 1

        else:

            self.persistence[machine] = 0

        return self.persistence[machine] >= AI_CONFIG["persistence_samples"]

    # =====================================================
    # ACTION
    # =====================================================

    def recommended_action(self, risk):

        actions = {

            "Healthy":
                "Continue Monitoring",

            "Monitor":
                "Inspect during next routine inspection.",

            "Warning":
                "Schedule maintenance within 24 hours.",

            "Critical":
                "Immediate inspection required."
        }

        return actions[risk]

    # =====================================================
    # NOTIFICATION
    # =====================================================

    def notification(self, risk):

        if risk == "Critical":

            return "WhatsApp + Dashboard"

        elif risk in ["Warning", "Monitor"]:

            return "Dashboard Only"

        return "None"

    # =====================================================
    # MAIN EVALUATION
    # =====================================================

    def evaluate(

        self,
        row,
        anomaly,
        history

    ):

        health = self.calculate_health_score(row)

        trend = self.calculate_trend(history)

        probability = self.calculate_failure_probability(

            health,

            anomaly,

            row["anomaly_score"],

            trend,

            row

        )

        risk = self.calculate_risk(

            health,

            probability

        )
        priority = self.calculate_priority(risk)
        persistent = self.check_persistence(

            row["machine_id"],
            anomaly

        )

        send_alert = (

            risk == "Critical"

            and persistent

        )

        return {

            "machine_id":
                row["machine_id"],

            "health_score":
                health,

            "risk_level":
                risk,

            "failure_probability":
                probability,

            "trend":
                trend,
                
            "priority": 
                priority,

            "persistent":
                persistent,

            "recommended_action":
                self.recommended_action(risk),

            "notification":
                self.notification(risk),

            "send_alert":
                send_alert,

            "requires_llm":
                risk in ["Warning", "Critical"]
        }

# =====================================================
# TREND ANALYSIS
# =====================================================

def calculate_trend(self, history_df):

    """
    Calculates overall equipment trend using all available sensors.

    Instead of monitoring only temperature, a composite
    equipment risk signal is created.

    Returns:
        Stable
        Increasing
        Rapidly Increasing
        Recovering
    """

    if len(history_df) < 5:

        return "Stable"

    risk_signal = (

        history_df["temperature"].astype(float) * 0.35 +

        history_df["vibration"].astype(float) * 45 +

        history_df["dust_level"].astype(float) * 0.20

    )

    slope = np.polyfit(

        np.arange(len(risk_signal)),

        risk_signal,

        1

    )[0]

    if slope >= 0.60:

        return "Rapidly Increasing"

    elif slope >= 0.20:

        return "Increasing"

    elif slope <= -0.30:

        return "Recovering"

    return "Stable"

# =====================================================
# FAILURE PROBABILITY
# =====================================================

def calculate_failure_probability(

    self,

    health,

    anomaly,

    trend,

    row

):

    """
    Estimates probability (%) that the machine may
    experience a failure in the near future.

    Health is the primary indicator.

    AI anomaly detection, trend and sensor thresholds
    progressively increase confidence in the prediction.
    """

    probability = (100 - health) * 0.80

    # ---------------------------------------------
    # Isolation Forest
    # ---------------------------------------------

    if anomaly == -1:

        probability += 15

    # ---------------------------------------------
    # Trend contribution
    # ---------------------------------------------

    if trend == "Increasing":

        probability += 10

    elif trend == "Rapidly Increasing":

        probability += 20

    elif trend == "Recovering":

        probability -= 5

    # ---------------------------------------------
    # Temperature contribution
    # ---------------------------------------------

    temperature = float(row["temperature"])

    if temperature >= 80:

        probability += 15

    elif temperature >= 70:

        probability += 10

    elif temperature >= 60:

        probability += 5

    # ---------------------------------------------
    # Vibration contribution
    # ---------------------------------------------

    vibration = float(row["vibration"])

    if vibration >= 2.0:

        probability += 20

    elif vibration >= 1.5:

        probability += 12

    elif vibration >= 1.0:

        probability += 6

    # ---------------------------------------------
    # Dust contribution
    # ---------------------------------------------

    dust = float(row["dust_level"])

    if dust >= 80:

        probability += 8

    elif dust >= 60:

        probability += 5

    elif dust >= 40:

        probability += 2

    # ---------------------------------------------
    # Clamp
    # ---------------------------------------------

    probability = max(

        0,

        min(

            100,

            probability

        )

    )

    return round(

        probability,

        1

    )

# =====================================================
# RISK CLASSIFICATION
# =====================================================

def calculate_risk(

    self,

    health,

    probability

):

    """
    Classify overall machine risk.

    Health acts as an override because a machine with
    poor health should never appear Healthy even if the
    current failure probability is temporarily low.
    """

    # Critical

    if health <= 50 or probability >= 80:

        return "Critical"

    # Warning

    elif health <= 70 or probability >= 55:

        return "Warning"

    # Monitor

    elif health <= 90 or probability >= 20:

        return "Monitor"

    return "Healthy"


# =====================================================
# PRIORITY
# =====================================================

def calculate_priority(

    self,

    risk

):

    priorities = {

        "Healthy": "P4",

        "Monitor": "P3",

        "Warning": "P2",

        "Critical": "P1"

    }

    return priorities[risk]

# =====================================================
# RECOMMENDED ACTION
# =====================================================

def recommended_action(

    self,

    risk

):

    actions = {

        "Healthy":

            "Continue normal production.",

        "Monitor":

            "Inspect during next preventive maintenance window.",

        "Warning":

            "Schedule maintenance within 24 hours.",

        "Critical":

            "Immediate shutdown inspection recommended."

    }

    return actions[risk]


# =====================================================
# NOTIFICATION POLICY
# =====================================================

def notification(

    self,

    risk

):

    notifications = {

        "Healthy":

            "None",

        "Monitor":

            "Dashboard Only",

        "Warning":

            "Dashboard + Email",

        "Critical":

            "Dashboard + WhatsApp + Email"

    }

    return notifications[risk]


# =====================================================
# DECISION EXPLANATION
# =====================================================

def explain_decision(

    self,

    health,

    probability,

    trend,

    anomaly,

    risk

):

    ai_result = (

        "Anomaly"

        if anomaly == -1

        else "Normal"

    )

    return (

        f"Health Score: {health:.1f}% | "

        f"Failure Probability: {probability:.1f}% | "

        f"Trend: {trend} | "

        f"AI: {ai_result} | "

        f"Risk: {risk}"

    )

# =====================================================
# PERSISTENCE CHECK
# =====================================================

def check_persistence(

    self,

    machine,

    anomaly

):

    """
    Prevent alert storms by ensuring that an anomaly
    persists for multiple evaluation cycles before
    triggering notifications.
    """

    if machine not in self.persistence:

        self.persistence[machine] = 0

    if anomaly == -1:

        self.persistence[machine] += 1

    else:

        self.persistence[machine] = 0

    return (

        self.persistence[machine]

        >=

        AI_CONFIG["persistence_samples"]

    )

# =====================================================
# MAIN DECISION ENGINE
# =====================================================

def evaluate(

    self,

    row,

    anomaly,

    history

):

    # ---------------------------------------------
    # Health
    # ---------------------------------------------

    health = self.calculate_health_score(

        row

    )

    # ---------------------------------------------
    # Trend
    # ---------------------------------------------

    trend = self.calculate_trend(

        history

    )

    # ---------------------------------------------
    # Failure Probability
    # ---------------------------------------------

    probability = self.calculate_failure_probability(

        health,

        anomaly,

        trend,

        row

    )

    # ---------------------------------------------
    # Risk Classification
    # ---------------------------------------------

    risk = self.calculate_risk(

        health,

        probability

    )

    # ---------------------------------------------
    # Priority
    # ---------------------------------------------

    priority = self.calculate_priority(

        risk

    )

    # ---------------------------------------------
    # Persistence
    # ---------------------------------------------

    persistent = self.check_persistence(

        row["machine_id"],

        anomaly

    )

    # ---------------------------------------------
    # Alert Decision
    # ---------------------------------------------

    send_alert = (

        risk == "Critical"

        and

        persistent

    )

    # ---------------------------------------------
    # Recommendation
    # ---------------------------------------------

    recommendation = self.recommended_action(

        risk

    )

    # ---------------------------------------------
    # Notification Policy
    # ---------------------------------------------

    notification = self.notification(

        risk

    )

    # ---------------------------------------------
    # Explain Decision
    # ---------------------------------------------

    decision_reason = self.explain_decision(

        health,

        probability,

        trend,

        anomaly,

        risk

    )

    # ---------------------------------------------
    # Return Decision Object
    # ---------------------------------------------

    return {

        "machine_id":

            row["machine_id"],

        "health_score":

            health,

        "failure_probability":

            probability,

        "risk_level":

            risk,

        "priority":

            priority,

        "trend":

            trend,

        "persistent":

            persistent,

        "recommended_action":

            recommendation,

        "notification":

            notification,

        "decision_reason":

            decision_reason,

        "send_alert":

            send_alert,

        "requires_llm":

            risk in [

                "Warning",

                "Critical"

            ]

    }