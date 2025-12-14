from typing import Dict, Any
import statistics

class RituximabInfusionPump:
    def __init__(self, total_dose_mg: float):
        self.total_dose = total_dose_mg
        self.dose_remaining = total_dose_mg

        # Rituximab FIRST infusion protocol
        self.rate = 50                     # mg/hr (initial rate)
        self.max_rate = 400                # mg/hr
        self.rate_increment = 50           # mg/hr
        self.increment_interval = 1800     # # of seconds in 30 minutes

        self.elapsed_time = 0              # seconds
        self.history = []                  # dose remaining over time
        self.status = "RUNNING"
        self.toxicity = False              # Placeholder for toxicity detection      

    def simulate_step(self) -> Dict[str, Any]:
   
        if self.status != "RUNNING":
            return self._build_response([])

        # Deliver drug (mg/sec)
        delivered = self.rate / 3600
        self.dose_remaining = max(self.dose_remaining - delivered, 0)

        self.elapsed_time += 1
        self.history.append(self.dose_remaining)

        alerts = []

        # Rate escalation every 30 minutes if no toxicity
        if (
            not self.toxicity and
            self.elapsed_time % self.increment_interval == 0 and
            self.rate < self.max_rate
        ):
            self.rate += self.rate_increment
            alerts.append(
                f"INFO: Rate increased to {self.rate} mg/hr as per protocol."
            )

        # Infusion complete
        if self.dose_remaining <= 0:
            self.status = "COMPLETED"
            alerts.append("CRITICAL: Rituximab infusion completed.")

        return self._build_response(alerts)

    def _calculate_trend(self):
        if len(self.history) < 3:
            return "insufficient data"

        diffs = [
            self.history[i] - self.history[i + 1]
            for i in range(len(self.history) - 1)
        ]

        avg = statistics.mean(diffs)

        if avg > 0.2:
            return "rapid infusion"
        elif avg > 0.05:
            return "normal infusion"
        return "slow infusion"

    def _build_response(self, alerts):         
        return {
            "status": self.status,
            "rate_mg_per_hr": self.rate,
            "dose_remaining_mg": round(self.dose_remaining, 2),
            "elapsed_minutes": round(self.elapsed_time / 60, 1),
            "trend": self._calculate_trend(),
            "alerts": alerts
        }
