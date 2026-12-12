"""
MamaCare Tracker — Core data tracking engine.
Manages all logging for baby sleep, mom sleep, feeds, meals, and mood.
"""

import json
import os
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from pathlib import Path

from models import (
    BabySleepEntry, MomSleepEntry, FeedEntry, MealEntry,
    MoodEntry, EPDSScreening, MomProfile, DailySummary,
    FeedType, MoodLevel, SleepQuality
)


DATA_DIR = Path(__file__).parent.parent / "data"


class MamaCareTracker:
    """Central tracker that manages all postpartum wellness data."""

    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir or DATA_DIR
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.profile: Optional[MomProfile] = None
        self.baby_sleep_log: List[BabySleepEntry] = []
        self.mom_sleep_log: List[MomSleepEntry] = []
        self.feed_log: List[FeedEntry] = []
        self.meal_log: List[MealEntry] = []
        self.mood_log: List[MoodEntry] = []
        self.epds_screenings: List[EPDSScreening] = []

        self._active_baby_sleep: Optional[BabySleepEntry] = None
        self._active_mom_sleep: Optional[MomSleepEntry] = None

        self._load_data()

    # ── Profile ────────────────────────────────────────────────

    def setup_profile(self, name: str, baby_name: str, baby_dob: str,
                      partner_name: str = None, support_contact: str = None,
                      doctor_contact: str = None) -> MomProfile:
        self.profile = MomProfile(
            name=name,
            baby_name=baby_name,
            baby_dob=datetime.strptime(baby_dob, "%Y-%m-%d"),
            partner_name=partner_name,
            support_contact=support_contact,
            doctor_contact=doctor_contact,
        )
        self.profile.update_weeks_postpartum()
        self._save_data()
        return self.profile

    # ── Baby Sleep ─────────────────────────────────────────────

    def start_baby_sleep(self, is_nap: bool = True, notes: str = None) -> BabySleepEntry:
        entry = BabySleepEntry(
            start_time=datetime.now(),
            is_nap=is_nap,
            notes=notes
        )
        self._active_baby_sleep = entry
        return entry

    def stop_baby_sleep(self) -> Optional[BabySleepEntry]:
        if self._active_baby_sleep:
            self._active_baby_sleep.finish()
            self.baby_sleep_log.append(self._active_baby_sleep)
            entry = self._active_baby_sleep
            self._active_baby_sleep = None
            self._save_data()
            return entry
        return None

    def log_baby_sleep(self, start: str, end: str, is_nap: bool = True, notes: str = None) -> BabySleepEntry:
        """Log a past baby sleep session. Times in 'HH:MM' or 'YYYY-MM-DD HH:MM' format."""
        start_dt = self._parse_time(start)
        end_dt = self._parse_time(end)
        entry = BabySleepEntry(start_time=start_dt, is_nap=is_nap, notes=notes)
        entry.finish(end_dt)
        self.baby_sleep_log.append(entry)
        self._save_data()
        return entry

    # ── Mom Sleep ──────────────────────────────────────────────

    def start_mom_sleep(self, notes: str = None) -> MomSleepEntry:
        entry = MomSleepEntry(start_time=datetime.now(), notes=notes)
        self._active_mom_sleep = entry
        return entry

    def stop_mom_sleep(self, quality: str = "light", interruptions: int = 0) -> Optional[MomSleepEntry]:
        if self._active_mom_sleep:
            q = SleepQuality(quality)
            self._active_mom_sleep.finish(quality=q, interruptions=interruptions)
            self.mom_sleep_log.append(self._active_mom_sleep)
            entry = self._active_mom_sleep
            self._active_mom_sleep = None
            self._save_data()
            return entry
        return None

    def log_mom_sleep(self, start: str, end: str, quality: str = "light",
                      interruptions: int = 0, notes: str = None) -> MomSleepEntry:
        start_dt = self._parse_time(start)
        end_dt = self._parse_time(end)
        entry = MomSleepEntry(start_time=start_dt, notes=notes)
        entry.finish(end_dt, SleepQuality(quality), interruptions)
        self.mom_sleep_log.append(entry)
        self._save_data()
        return entry

    # ── Feeding ────────────────────────────────────────────────

    def log_feed(self, feed_type: str, duration_minutes: float = None,
                 amount_ml: float = None, notes: str = None) -> FeedEntry:
        entry = FeedEntry(
            feed_type=FeedType(feed_type),
            duration_minutes=duration_minutes,
            amount_ml=amount_ml,
            notes=notes
        )
        self.feed_log.append(entry)
        self._save_data()
        return entry

    # ── Mom Meals ──────────────────────────────────────────────

    def log_meal(self, meal_type: str, description: str,
                 water_ml: float = 0, notes: str = None) -> MealEntry:
        entry = MealEntry(
            meal_type=meal_type.lower(),
            description=description,
            water_ml=water_ml,
            notes=notes
        )
        self.meal_log.append(entry)
        self._save_data()
        return entry

    # ── Mood ───────────────────────────────────────────────────

    def log_mood(self, mood: str, energy: int = 3, anxiety: int = 1,
                 bonding: int = 3, notes: str = None) -> MoodEntry:
        entry = MoodEntry(
            mood=MoodLevel(mood),
            energy_level=energy,
            anxiety_level=anxiety,
            bonding_feeling=bonding,
            notes=notes
        )
        self.mood_log.append(entry)
        self._save_data()
        return entry

    # ── EPDS Screening ─────────────────────────────────────────

    def log_epds(self, answers: List[int]) -> EPDSScreening:
        """Log EPDS screening. answers = list of 10 ints (0-3 each)."""
        if len(answers) != 10:
            raise ValueError("EPDS requires exactly 10 answers (0-3 each)")
        screening = EPDSScreening(
            q1_laugh=answers[0], q2_enjoyment=answers[1],
            q3_blame=answers[2], q4_anxious=answers[3],
            q5_scared=answers[4], q6_overwhelmed=answers[5],
            q7_difficulty_sleeping=answers[6], q8_sad=answers[7],
            q9_crying=answers[8], q10_self_harm=answers[9],
        )
        self.epds_screenings.append(screening)
        self._save_data()
        return screening

    # ── Queries ────────────────────────────────────────────────

    def get_today_entries(self) -> Dict:
        today = datetime.now().date()
        return {
            "baby_sleep": [e for e in self.baby_sleep_log if e.start_time.date() == today],
            "mom_sleep": [e for e in self.mom_sleep_log if e.start_time.date() == today],
            "feeds": [e for e in self.feed_log if e.timestamp.date() == today],
            "meals": [e for e in self.meal_log if e.timestamp.date() == today],
            "moods": [e for e in self.mood_log if e.timestamp.date() == today],
        }

    def get_entries_for_date(self, date: datetime) -> Dict:
        d = date.date() if isinstance(date, datetime) else date
        return {
            "baby_sleep": [e for e in self.baby_sleep_log if e.start_time.date() == d],
            "mom_sleep": [e for e in self.mom_sleep_log if e.start_time.date() == d],
            "feeds": [e for e in self.feed_log if e.timestamp.date() == d],
            "meals": [e for e in self.meal_log if e.timestamp.date() == d],
            "moods": [e for e in self.mood_log if e.timestamp.date() == d],
        }

    def get_last_n_days(self, n: int = 7) -> List[Dict]:
        results = []
        for i in range(n):
            date = datetime.now() - timedelta(days=i)
            results.append({
                "date": date.strftime("%Y-%m-%d"),
                "entries": self.get_entries_for_date(date)
            })
        return results

    def get_mom_sleep_total_today(self) -> float:
        today_sleep = [e for e in self.mom_sleep_log if e.start_time.date() == datetime.now().date()]
        return sum(e.duration_minutes or 0 for e in today_sleep) / 60

    def get_baby_sleep_total_today(self) -> float:
        today_sleep = [e for e in self.baby_sleep_log if e.start_time.date() == datetime.now().date()]
        return sum(e.duration_minutes or 0 for e in today_sleep) / 60

    def get_feed_count_today(self) -> int:
        today = datetime.now().date()
        return len([e for e in self.feed_log if e.timestamp.date() == today])

    def get_last_feed_time(self) -> Optional[datetime]:
        if self.feed_log:
            return max(e.timestamp for e in self.feed_log)
        return None

    def get_mom_water_today(self) -> float:
        today = datetime.now().date()
        return sum(e.water_ml for e in self.meal_log if e.timestamp.date() == today)

    # ── Persistence ────────────────────────────────────────────

    def _save_data(self):
        data = {
            "profile": self.profile.model_dump(mode="json") if self.profile else None,
            "baby_sleep": [e.model_dump(mode="json") for e in self.baby_sleep_log],
            "mom_sleep": [e.model_dump(mode="json") for e in self.mom_sleep_log],
            "feeds": [e.model_dump(mode="json") for e in self.feed_log],
            "meals": [e.model_dump(mode="json") for e in self.meal_log],
            "moods": [e.model_dump(mode="json") for e in self.mood_log],
            "epds": [e.model_dump(mode="json") for e in self.epds_screenings],
        }
        with open(self.data_dir / "mamacare_data.json", "w") as f:
            json.dump(data, f, indent=2, default=str)

    def _load_data(self):
        filepath = self.data_dir / "mamacare_data.json"
        if not filepath.exists():
            return

        try:
            with open(filepath) as f:
                data = json.load(f)

            if data.get("profile"):
                self.profile = MomProfile(**data["profile"])

            self.baby_sleep_log = [BabySleepEntry(**e) for e in data.get("baby_sleep", [])]
            self.mom_sleep_log = [MomSleepEntry(**e) for e in data.get("mom_sleep", [])]
            self.feed_log = [FeedEntry(**e) for e in data.get("feeds", [])]
            self.meal_log = [MealEntry(**e) for e in data.get("meals", [])]
            self.mood_log = [MoodEntry(**e) for e in data.get("moods", [])]
            self.epds_screenings = [EPDSScreening(**e) for e in data.get("epds", [])]
        except Exception as e:
            print(f"⚠️  Could not load saved data: {e}")

    # ── Helpers ────────────────────────────────────────────────

    def _parse_time(self, time_str: str) -> datetime:
        """Parse flexible time input."""
        today = datetime.now().date()
        for fmt in ["%Y-%m-%d %H:%M", "%H:%M", "%I:%M %p", "%I:%M%p"]:
            try:
                dt = datetime.strptime(time_str.strip(), fmt)
                if fmt in ["%H:%M", "%I:%M %p", "%I:%M%p"]:
                    dt = dt.replace(year=today.year, month=today.month, day=today.day)
                return dt
            except ValueError:
                continue
        raise ValueError(f"Cannot parse time: {time_str}. Use HH:MM or YYYY-MM-DD HH:MM")
