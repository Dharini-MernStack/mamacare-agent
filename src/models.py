"""
MamaCare Data Models
All the data structures for tracking mom & baby wellness.
"""

from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from typing import Optional, List
from enum import Enum
import uuid


class FeedType(str, Enum):
    BREAST_LEFT = "breast_left"
    BREAST_RIGHT = "breast_right"
    BOTTLE_FORMULA = "bottle_formula"
    BOTTLE_EXPRESSED = "bottle_expressed"
    SOLID_FOOD = "solid_food"


class MoodLevel(str, Enum):
    GREAT = "great"          # 😊
    GOOD = "good"            # 🙂
    OKAY = "okay"            # 😐
    LOW = "low"              # 😔
    STRUGGLING = "struggling" # 😢


class SleepQuality(str, Enum):
    DEEP = "deep"
    LIGHT = "light"
    RESTLESS = "restless"
    INTERRUPTED = "interrupted"


# ── Baby Sleep Log ──────────────────────────────────────────────

class BabySleepEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_minutes: Optional[float] = None
    is_nap: bool = True  # True = nap, False = nighttime sleep
    notes: Optional[str] = None

    def finish(self, end: Optional[datetime] = None):
        self.end_time = end or datetime.now()
        self.duration_minutes = (self.end_time - self.start_time).total_seconds() / 60


# ── Mom Sleep Log ───────────────────────────────────────────────

class MomSleepEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_minutes: Optional[float] = None
    quality: SleepQuality = SleepQuality.LIGHT
    interruptions: int = 0
    notes: Optional[str] = None

    def finish(self, end: Optional[datetime] = None, quality: SleepQuality = SleepQuality.LIGHT, interruptions: int = 0):
        self.end_time = end or datetime.now()
        self.duration_minutes = (self.end_time - self.start_time).total_seconds() / 60
        self.quality = quality
        self.interruptions = interruptions


# ── Feed Log ────────────────────────────────────────────────────

class FeedEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp: datetime = Field(default_factory=datetime.now)
    feed_type: FeedType
    duration_minutes: Optional[float] = None  # for breastfeeding
    amount_ml: Optional[float] = None          # for bottle
    notes: Optional[str] = None


# ── Mom Meal Log ────────────────────────────────────────────────

class MealEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp: datetime = Field(default_factory=datetime.now)
    meal_type: str  # breakfast, lunch, dinner, snack
    description: str
    water_ml: float = 0
    notes: Optional[str] = None


# ── Mood Check-in ──────────────────────────────────────────────

class MoodEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp: datetime = Field(default_factory=datetime.now)
    mood: MoodLevel
    energy_level: int = Field(ge=1, le=5, default=3)  # 1-5 scale
    anxiety_level: int = Field(ge=1, le=5, default=1)  # 1-5 scale
    bonding_feeling: int = Field(ge=1, le=5, default=3)  # connection with baby
    notes: Optional[str] = None


# ── Edinburgh Postnatal Depression Scale (EPDS) ────────────────

class EPDSScreening(BaseModel):
    """Edinburgh Postnatal Depression Scale — gold standard screening tool"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp: datetime = Field(default_factory=datetime.now)
    q1_laugh: int = Field(ge=0, le=3, description="I have been able to laugh and see the funny side of things")
    q2_enjoyment: int = Field(ge=0, le=3, description="I have looked forward with enjoyment to things")
    q3_blame: int = Field(ge=0, le=3, description="I have blamed myself unnecessarily when things went wrong")
    q4_anxious: int = Field(ge=0, le=3, description="I have been anxious or worried for no good reason")
    q5_scared: int = Field(ge=0, le=3, description="I have felt scared or panicky for no very good reason")
    q6_overwhelmed: int = Field(ge=0, le=3, description="Things have been getting on top of me")
    q7_difficulty_sleeping: int = Field(ge=0, le=3, description="I have been so unhappy that I have had difficulty sleeping")
    q8_sad: int = Field(ge=0, le=3, description="I have felt sad or miserable")
    q9_crying: int = Field(ge=0, le=3, description="I have been so unhappy that I have been crying")
    q10_self_harm: int = Field(ge=0, le=3, description="The thought of harming myself has occurred to me")

    @property
    def total_score(self) -> int:
        return sum([
            self.q1_laugh, self.q2_enjoyment, self.q3_blame,
            self.q4_anxious, self.q5_scared, self.q6_overwhelmed,
            self.q7_difficulty_sleeping, self.q8_sad, self.q9_crying,
            self.q10_self_harm
        ])

    @property
    def risk_level(self) -> str:
        score = self.total_score
        if score <= 8:
            return "low"
        elif score <= 12:
            return "moderate"
        else:
            return "high"

    @property
    def has_self_harm_risk(self) -> bool:
        return self.q10_self_harm > 0


# ── Mom Profile ─────────────────────────────────────────────────

class MomProfile(BaseModel):
    name: str
    baby_name: str
    baby_dob: datetime
    weeks_postpartum: Optional[int] = None
    partner_name: Optional[str] = None
    support_contact: Optional[str] = None  # emergency support person
    doctor_contact: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)

    def update_weeks_postpartum(self):
        self.weeks_postpartum = int((datetime.now() - self.baby_dob).days / 7)


# ── Daily Summary ───────────────────────────────────────────────

class DailySummary(BaseModel):
    date: datetime
    mom_total_sleep_hrs: float = 0
    baby_total_sleep_hrs: float = 0
    total_feeds: int = 0
    mom_meals_count: int = 0
    mom_water_ml: float = 0
    avg_mood: Optional[float] = None
    avg_energy: Optional[float] = None
    insights: List[str] = []
    alerts: List[str] = []
    encouragement: str = ""
