from datetime import datetime


class AlertService:

    def __init__(self):

        self.history = []

    # --------------------------------------------------

    def process(self, decision):

        alert = {

            "timestamp": datetime.now(),

            "machine_id": decision["machine_id"],

            "health_score": decision["health_score"],

            "failure_probability":
                decision["failure_probability"],

            "risk_level":
                decision["risk_level"],

            "trend":
                decision["trend"],

            "priority":
                decision["priority"],

            "recommended_action":
                decision["recommended_action"],

            "notification":
                decision["notification"],

            "send_alert":
                decision["send_alert"],

            "reason":
                decision["reason"]

        }

        # Store only actionable events
        if decision["risk_level"] in ["Monitor", "Warning", "Critical"]:

            self.history.append(alert)

        return alert

    # --------------------------------------------------

    def get_history(self):

        return self.history[-200:]