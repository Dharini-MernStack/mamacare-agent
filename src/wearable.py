"""
MamaCare Wearable Sync Layer
Future-ready architecture for wearable device integration.

Designed to sync with:
- Smartwatches (Apple Watch, Fitbit, Garmin)
- Baby monitors (Owlet, Nanit)
- Custom MamaCare wearable band (future hardware)

Currently provides simulated data and the sync interface contract.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Protocol
from dataclasses import dataclass
from enum import Enum


class DeviceType(str, Enum):
    MOM_WATCH = "mom_smartwatch"
    BABY_MONITOR = "baby_monitor"
    MOM_BAND = "mamacare_band"      # Future custom hardware
    BABY_SOCK = "baby_smart_sock"    # e.g., Owlet


@dataclass
class WearableReading:
    """A single reading from a wearable device."""
    device_type: DeviceType
    timestamp: datetime
    metric: str          # e.g., "heart_rate", "sleep_state", "movement"
    value: float
    unit: str
    metadata: Dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class WearableProvider(Protocol):
    """Interface that all wearable integrations must implement."""

    def connect(self) -> bool: ...
    def disconnect(self) -> bool: ...
    def is_connected(self) -> bool: ...
    def get_latest_readings(self) -> List[WearableReading]: ...
    def get_readings_since(self, since: datetime) -> List[WearableReading]: ...
    def get_sleep_data(self) -> Dict: ...
    def get_heart_rate(self) -> Optional[float]: ...


class SimulatedMomWatch:
    """
    Simulated smartwatch for development/demo.
    In production, this would be replaced by Apple HealthKit / Fitbit API integration.
    """

    def __init__(self):
        self._connected = False
        self._readings: List[WearableReading] = []

    def connect(self) -> bool:
        self._connected = True
        print("🔗 [Simulated] Mom smartwatch connected")
        return True

    def disconnect(self) -> bool:
        self._connected = False
        return True

    def is_connected(self) -> bool:
        return self._connected

    def get_latest_readings(self) -> List[WearableReading]:
        """Generate simulated readings."""
        import random
        now = datetime.now()
        return [
            WearableReading(
                device_type=DeviceType.MOM_WATCH,
                timestamp=now,
                metric="heart_rate",
                value=random.randint(62, 95),
                unit="bpm",
            ),
            WearableReading(
                device_type=DeviceType.MOM_WATCH,
                timestamp=now,
                metric="steps",
                value=random.randint(500, 5000),
                unit="steps",
            ),
            WearableReading(
                device_type=DeviceType.MOM_WATCH,
                timestamp=now,
                metric="stress_level",
                value=random.randint(20, 80),
                unit="score",
            ),
        ]

    def get_readings_since(self, since: datetime) -> List[WearableReading]:
        return [r for r in self._readings if r.timestamp >= since]

    def get_sleep_data(self) -> Dict:
        """Simulated sleep data from watch accelerometer + heart rate."""
        import random
        return {
            "total_sleep_minutes": random.randint(180, 420),
            "deep_sleep_minutes": random.randint(30, 120),
            "light_sleep_minutes": random.randint(90, 240),
            "rem_sleep_minutes": random.randint(20, 90),
            "awake_minutes": random.randint(15, 90),
            "interruptions": random.randint(1, 6),
            "sleep_score": random.randint(30, 85),
            "resting_heart_rate": random.randint(58, 72),
        }

    def get_heart_rate(self) -> Optional[float]:
        import random
        return random.randint(62, 95)


class SimulatedBabyMonitor:
    """
    Simulated baby monitor for development/demo.
    In production: Owlet API, Nanit API, or custom BLE sensor.
    """

    def __init__(self):
        self._connected = False

    def connect(self) -> bool:
        self._connected = True
        print("🔗 [Simulated] Baby monitor connected")
        return True

    def disconnect(self) -> bool:
        self._connected = False
        return True

    def is_connected(self) -> bool:
        return self._connected

    def get_latest_readings(self) -> List[WearableReading]:
        import random
        now = datetime.now()
        return [
            WearableReading(
                device_type=DeviceType.BABY_MONITOR,
                timestamp=now,
                metric="sleep_state",
                value=random.choice([0, 1]),  # 0=awake, 1=sleeping
                unit="state",
                metadata={"state_name": random.choice(["awake", "light_sleep", "deep_sleep"])},
            ),
            WearableReading(
                device_type=DeviceType.BABY_MONITOR,
                timestamp=now,
                metric="room_temperature",
                value=round(random.uniform(18, 24), 1),
                unit="celsius",
            ),
            WearableReading(
                device_type=DeviceType.BABY_MONITOR,
                timestamp=now,
                metric="ambient_noise",
                value=random.randint(20, 60),
                unit="decibels",
            ),
        ]

    def get_sleep_data(self) -> Dict:
        import random
        return {
            "total_sleep_minutes": random.randint(240, 960),
            "longest_stretch_minutes": random.randint(60, 300),
            "nap_count": random.randint(2, 5),
            "night_wakings": random.randint(1, 5),
            "avg_nap_duration_minutes": random.randint(30, 120),
        }

    def get_heart_rate(self) -> Optional[float]:
        import random
        return random.randint(100, 160)  # Normal baby HR


class WearableSyncManager:
    """
    Manages all wearable device connections and data syncing.
    Acts as middleware between devices and the MamaCare tracker.
    """

    def __init__(self):
        self.devices: Dict[str, object] = {}
        self.sync_history: List[Dict] = []

    def register_device(self, name: str, device) -> bool:
        self.devices[name] = device
        return True

    def connect_all(self) -> Dict[str, bool]:
        results = {}
        for name, device in self.devices.items():
            try:
                results[name] = device.connect()
            except Exception as e:
                results[name] = False
                print(f"⚠️ Failed to connect {name}: {e}")
        return results

    def sync_all(self) -> Dict:
        """Sync data from all connected devices."""
        sync_data = {
            "timestamp": datetime.now().isoformat(),
            "devices": {},
        }

        for name, device in self.devices.items():
            if device.is_connected():
                try:
                    readings = device.get_latest_readings()
                    sleep_data = device.get_sleep_data()
                    sync_data["devices"][name] = {
                        "readings": [
                            {"metric": r.metric, "value": r.value, "unit": r.unit}
                            for r in readings
                        ],
                        "sleep": sleep_data,
                    }
                except Exception as e:
                    sync_data["devices"][name] = {"error": str(e)}

        self.sync_history.append(sync_data)
        return sync_data

    def get_combined_insights(self) -> Dict:
        """Combine data from mom watch + baby monitor for correlated insights."""
        latest = self.sync_all()

        insights = {
            "mom_metrics": {},
            "baby_metrics": {},
            "correlations": [],
        }

        mom_data = latest["devices"].get("mom_watch", {})
        baby_data = latest["devices"].get("baby_monitor", {})

        if mom_data.get("sleep") and baby_data.get("sleep"):
            mom_sleep = mom_data["sleep"].get("total_sleep_minutes", 0)
            baby_wakings = baby_data["sleep"].get("night_wakings", 0)

            insights["mom_metrics"] = mom_data
            insights["baby_metrics"] = baby_data

            if baby_wakings >= 4 and mom_sleep < 300:
                insights["correlations"].append(
                    f"Baby woke {baby_wakings} times → Mom got only "
                    f"{mom_sleep // 60}h {mom_sleep % 60}m sleep. "
                    f"Consider having partner handle alternating wake-ups."
                )

            mom_stress = None
            for r in mom_data.get("readings", []):
                if r["metric"] == "stress_level":
                    mom_stress = r["value"]

            if mom_stress and mom_stress > 60:
                insights["correlations"].append(
                    f"Mom's stress level is elevated ({mom_stress}/100). "
                    f"Time for a self-care break — even 10 minutes helps."
                )

        return insights


# ── Factory for quick setup ────────────────────────────────────

def create_demo_wearable_system() -> WearableSyncManager:
    """Create a demo wearable system with simulated devices."""
    manager = WearableSyncManager()
    manager.register_device("mom_watch", SimulatedMomWatch())
    manager.register_device("baby_monitor", SimulatedBabyMonitor())
    manager.connect_all()
    return manager
