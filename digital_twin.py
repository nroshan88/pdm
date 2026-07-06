import random
from dataclasses import dataclass

# ==========================================================
# Industrial Assets
# ==========================================================

ASSETS = [

    "Hydraulic Press 03",
    "CNC Machine 01",
    "Robotic Arm 02",
    "Conveyor Motor 04",
    "Cooling Pump 05",
    "Packaging Unit 06",
    "Industrial Fan 07",
    "Air Compressor 08"

]

# ==========================================================
# Machine States
# ==========================================================

HEALTHY = "Healthy"

HIGH_LOAD = "High Load"

BEARING_WEAR = "Bearing Wear"

OVERHEATING = "Overheating"

MAINTENANCE = "Maintenance"

# ==========================================================
# Digital Twin
# ==========================================================

@dataclass

class DigitalTwin:

    machine_id: str

    cycle: int = 0

    state: str = HEALTHY

    temperature: float = 45

    vibration: float = 0.60

    dust: float = 25

    humidity: float = 55

    def update_state(self):

        self.cycle += 1

        c = self.cycle % 600

        if c < 180:

            self.state = HEALTHY

        elif c < 300:

            self.state = HIGH_LOAD

        elif c < 450:

            self.state = BEARING_WEAR

        elif c < 540:

            self.state = OVERHEATING

        else:

            self.state = MAINTENANCE

    def generate(self):

        self.update_state()

        if self.state == HEALTHY:

            self.temperature = random.normalvariate(45,2)

            self.vibration = random.normalvariate(0.60,0.05)

            self.dust = random.normalvariate(22,4)

            self.humidity = random.normalvariate(55,3)

        elif self.state == HIGH_LOAD:

            self.temperature = random.normalvariate(56,2)

            self.vibration = random.normalvariate(0.90,0.08)

            self.dust = random.normalvariate(30,5)

            self.humidity = random.normalvariate(54,3)

        elif self.state == BEARING_WEAR:

            self.temperature += random.uniform(0.15,0.35)

            self.vibration += random.uniform(0.02,0.05)

            self.dust += random.uniform(0.10,0.40)

            self.humidity = random.normalvariate(53,3)

        elif self.state == OVERHEATING:

            self.temperature += random.uniform(0.30,0.60)

            self.vibration += random.uniform(0.05,0.08)

            self.dust += random.uniform(0.30,0.60)

            self.humidity = random.normalvariate(50,3)

        elif self.state == MAINTENANCE:

            self.temperature = random.normalvariate(44,1)

            self.vibration = random.normalvariate(0.55,0.04)

            self.dust = random.normalvariate(18,2)

            self.humidity = random.normalvariate(56,2)

        return {

            "machine_id": self.machine_id,

            "state": self.state,

            "temperature": round(self.temperature,2),

            "dust_level": round(self.dust,2),

            "vibration": round(self.vibration,3),

            "humidity": round(self.humidity,2)

        }


# ==========================================================
# Factory
# ==========================================================

factory = [

    DigitalTwin(asset)

    for asset in ASSETS

]


def get_factory_snapshot():

    readings = []

    for twin in factory:

        readings.append(

            twin.generate()

        )

    return readings