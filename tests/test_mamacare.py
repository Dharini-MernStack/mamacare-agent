"""Tests for MamaCare Agent."""

import sys
import os
import tempfile
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from models import *
from tracker import MamaCareTracker
from insights import InsightEngine
from companion import MamaCareCompanion
from wearable import create_demo_wearable_system


def test_profile_setup():
    with tempfile.TemporaryDirectory() as tmp:
        tracker = MamaCareTracker(data_dir=Path(tmp))
        profile = tracker.setup_profile("Sarah", "Luna", "2026-11-15")
        assert profile.name == "Sarah"
        assert profile.baby_name == "Luna"
        assert profile.weeks_postpartum is not None
        print("✅ Profile setup works")


def test_baby_sleep():
    with tempfile.TemporaryDirectory() as tmp:
        tracker = MamaCareTracker(data_dir=Path(tmp))
        entry = tracker.start_baby_sleep(is_nap=True)
        assert entry.is_nap is True
        stopped = tracker.stop_baby_sleep()
        assert stopped is not None
        assert stopped.duration_minutes is not None
        assert len(tracker.baby_sleep_log) == 1
        print("✅ Baby sleep tracking works")


def test_mom_sleep():
    with tempfile.TemporaryDirectory() as tmp:
        tracker = MamaCareTracker(data_dir=Path(tmp))
        entry = tracker.start_mom_sleep()
        stopped = tracker.stop_mom_sleep(quality="light", interruptions=2)
        assert stopped is not None
        assert stopped.interruptions == 2
        print("✅ Mom sleep tracking works")


def test_feed_logging():
    with tempfile.TemporaryDirectory() as tmp:
        tracker = MamaCareTracker(data_dir=Path(tmp))
        entry = tracker.log_feed("breast_left", duration_minutes=15)
        assert entry.feed_type == FeedType.BREAST_LEFT
        assert tracker.get_feed_count_today() == 1
        print("✅ Feed logging works")


def test_meal_logging():
    with tempfile.TemporaryDirectory() as tmp:
        tracker = MamaCareTracker(data_dir=Path(tmp))
        entry = tracker.log_meal("breakfast", "oatmeal with fruit", water_ml=250)
        assert entry.meal_type == "breakfast"
        assert tracker.get_mom_water_today() == 250
        print("✅ Meal logging works")


def test_mood_logging():
    with tempfile.TemporaryDirectory() as tmp:
        tracker = MamaCareTracker(data_dir=Path(tmp))
        entry = tracker.log_mood("good", energy=4, anxiety=1, bonding=4)
        assert entry.mood == MoodLevel.GOOD
        assert entry.energy_level == 4
        print("✅ Mood logging works")


def test_epds():
    with tempfile.TemporaryDirectory() as tmp:
        tracker = MamaCareTracker(data_dir=Path(tmp))
        answers = [1, 1, 1, 1, 1, 1, 1, 1, 1, 0]  # Score = 9
        screening = tracker.log_epds(answers)
        assert screening.total_score == 9
        assert screening.risk_level == "moderate"
        assert screening.has_self_harm_risk is False
        print("✅ EPDS screening works")


def test_epds_high_risk():
    screening = EPDSScreening(
        q1_laugh=3, q2_enjoyment=3, q3_blame=3, q4_anxious=3, q5_scared=3,
        q6_overwhelmed=3, q7_difficulty_sleeping=3, q8_sad=3, q9_crying=3, q10_self_harm=2
    )
    assert screening.total_score == 29
    assert screening.risk_level == "high"
    assert screening.has_self_harm_risk is True
    print("✅ EPDS high risk detection works")


def test_insight_engine():
    engine = InsightEngine()
    entries = {
        "baby_sleep": [BabySleepEntry(start_time=datetime.now() - timedelta(hours=2),
                                       end_time=datetime.now() - timedelta(hours=1),
                                       duration_minutes=60, is_nap=True)],
        "mom_sleep": [MomSleepEntry(start_time=datetime.now() - timedelta(hours=6),
                                     end_time=datetime.now() - timedelta(hours=2),
                                     duration_minutes=240, quality=SleepQuality.LIGHT,
                                     interruptions=3)],
        "feeds": [FeedEntry(feed_type=FeedType.BREAST_LEFT, duration_minutes=15)] * 3,
        "meals": [MealEntry(meal_type="breakfast", description="oatmeal", water_ml=250)],
        "moods": [MoodEntry(mood=MoodLevel.OKAY, energy_level=3, anxiety_level=2, bonding_feeling=3)],
    }
    summary = engine.generate_daily_summary(entries)
    assert summary.mom_total_sleep_hrs == 4.0
    assert summary.total_feeds == 3
    assert len(summary.insights) > 0
    assert summary.encouragement != ""
    print("✅ Insight engine works")
    print(f"   Generated {len(summary.insights)} insights, {len(summary.alerts)} alerts")


def test_companion_chat():
    companion = MamaCareCompanion()
    # Redirect data to temp dir
    import tempfile
    companion.tracker = MamaCareTracker(data_dir=Path(tempfile.mkdtemp()))

    # Test greeting
    resp = companion.process("hello")
    assert "Welcome" in resp or "mama" in resp.lower()
    print("✅ Companion greeting works")

    # Test profile setup
    resp = companion.process("profile: Sarah, Luna, 2026-11-15")
    assert "Sarah" in resp
    assert "Luna" in resp
    print("✅ Companion profile setup works")

    # Test feed logging
    resp = companion.process("fed baby left side 15 min")
    assert "Feed logged" in resp or "feed" in resp.lower()
    print("✅ Companion feed logging works")

    # Test mood
    resp = companion.process("feeling good today")
    assert len(resp) > 0
    print("✅ Companion mood handling works")

    # Test crisis response
    resp = companion.process("I want to hurt myself")
    assert "1-800-944-4773" in resp
    print("✅ Crisis response works (includes helpline)")

    # Test help
    resp = companion.process("help")
    assert "BABY SLEEP" in resp
    print("✅ Help menu works")


def test_wearable_system():
    manager = create_demo_wearable_system()
    sync_data = manager.sync_all()
    assert "mom_watch" in sync_data["devices"]
    assert "baby_monitor" in sync_data["devices"]

    insights = manager.get_combined_insights()
    assert "mom_metrics" in insights
    assert "baby_metrics" in insights
    print("✅ Wearable system works")
    print(f"   Correlations found: {len(insights['correlations'])}")


def test_data_persistence():
    with tempfile.TemporaryDirectory() as tmp:
        # Create and save data
        tracker1 = MamaCareTracker(data_dir=Path(tmp))
        tracker1.setup_profile("Sarah", "Luna", "2026-11-15")
        tracker1.log_feed("breast_left", duration_minutes=15)
        tracker1.log_meal("breakfast", "oatmeal", water_ml=300)
        tracker1.log_mood("good", energy=4)

        # Reload from disk
        tracker2 = MamaCareTracker(data_dir=Path(tmp))
        assert tracker2.profile.name == "Sarah"
        assert len(tracker2.feed_log) == 1
        assert len(tracker2.meal_log) == 1
        assert len(tracker2.mood_log) == 1
        print("✅ Data persistence works")


if __name__ == "__main__":
    print("\n🤱 MamaCare Agent — Test Suite")
    print("=" * 42)

    test_profile_setup()
    test_baby_sleep()
    test_mom_sleep()
    test_feed_logging()
    test_meal_logging()
    test_mood_logging()
    test_epds()
    test_epds_high_risk()
    test_insight_engine()
    test_companion_chat()
    test_wearable_system()
    test_data_persistence()

    print("\n" + "=" * 42)
    print("🌟 All tests passed! MamaCare is ready. 💜\n")
