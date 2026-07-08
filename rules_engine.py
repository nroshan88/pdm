from datetime import datetime, timedelta


class RulesEngine:

    def __init__(self):

        self.cooldowns = {}

        self.cooldown_minutes = 30

    # --------------------------------------------------

    def cooldown_active(self, machine):

        if machine not in self.cooldowns:
            return False

        return (
            datetime.now() - self.cooldowns[machine]
        ) < timedelta(minutes=self.cooldown_minutes)

    # --------------------------------------------------

    def update_cooldown(self, machine):

        self.cooldowns[machine] = datetime.now()

    # --------------------------------------------------

    def evaluate(self, decision):

        machine = decision["machine_id"]

        risk = decision["risk_level"]

        probability = decision["failure_probability"]

        # ----------------------------------------
        # Healthy
        # ----------------------------------------

        if risk == "Healthy":

            decision["send_alert"] = False

            decision["reason"] = "Asset operating normally."

            return decision

        # ----------------------------------------
        # Monitor
        # ----------------------------------------

        if risk == "Monitor":

            decision["send_alert"] = False

            decision["reason"] = (
                "Maintenance planning recommended."
            )

            return decision

        # ----------------------------------------
        # Warning
        # ----------------------------------------

        if risk == "Warning":

            if probability < 60:

                decision["send_alert"] = False

                decision["reason"] = (
                    "Warning recorded for dashboard."
                )

                return decision

            if self.cooldown_active(machine):

                decision["send_alert"] = False

                decision["reason"] = (
                    "Alert suppressed (cooldown active)."
                )

                return decision

            self.update_cooldown(machine)

            decision["send_alert"] = True

            decision["reason"] = (
                "Supervisor notification approved."
            )

            return decision

        # ----------------------------------------
        # Critical
        # ----------------------------------------

        if self.cooldown_active(machine):

            decision["send_alert"] = False

            decision["reason"] = (
                "Critical alert suppressed during cooldown."
            )

            return decision

        self.update_cooldown(machine)

        decision["send_alert"] = True

        decision["reason"] = (
            "Immediate maintenance notification."
        )

        return decision