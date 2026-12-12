"""
MamaCare Insight Engine
Analyzes tracking data to generate personalized insights, alerts, and encouragement.
This is the brain of MamaCare — turning raw data into mama-friendly wisdom.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from models import (
    MomProfile, DailySummary, MoodLevel, SleepQuality,
    BabySleepEntry, MomSleepEntry, FeedEntry, MealEntry, MoodEntry
)

import random


# ── Encouragement Messages ──────────────────────────────────────

ENCOURAGEMENTS = [
    "You're doing an incredible job, mama. 💜 Every small step counts.",
    "Remember: a good enough mom is the best kind of mom. You ARE enough.",
    "Your baby is so lucky to have you. Take a deep breath — you've got this. 🌸",
    "It's okay to not be okay. Asking for help is a sign of strength, not weakness.",
    "One hour at a time, one feed at a time. You're building something beautiful.",
    "The dishes can wait. Your rest matters. You matter. 💛",
    "No one expects perfection. Your love is more than enough.",
    "You survived another day of being an amazing mom. Celebrate that! 🎉",
    "Tired is not a character flaw — it's proof you're giving your all.",
    "Your baby doesn't need a perfect mom. They just need YOU. 🤱",
    "It's okay to miss your old life AND love your new one at the same time.",
    "Every time you feed, soothe, or hold your baby — you're building their world.",
    "Sleep deprivation is temporary. Your bond with your baby is forever. 💜",
    "You're not just surviving — you're learning, growing, and loving.",
    "Take 5 minutes just for you today. You deserve it, mama."
]

HYDRATION_NUDGES = [
    "💧 Hey mama, have you had water recently? Staying hydrated helps with milk supply and energy!",
    "💧 Quick reminder: grab a glass of water! Your body is working overtime.",
    "💧 Water check! Even a few sips count. Keep a bottle near your nursing spot.",
]

MEAL_NUDGES = [
    "🍽️ You haven't logged a meal in a while. Even a quick snack helps keep your energy up!",
    "🍽️ Mama needs fuel too! How about a banana, some nuts, or a yogurt?",
    "🍽️ Feeding yourself is just as important as feeding baby. What can you eat right now?",
]

SLEEP_SYMPATHY = [
    "I see you're running on very little sleep. You're tougher than you think. 💪",
    "Sleep debt is real and hard. Can someone take the baby for even 30 minutes today?",
    "You're in the trenches right now. This phase WILL pass. Hang in there, mama. 🌙",
]


class InsightEngine:
    """Generates insights, alerts, and encouragement from tracking data."""

    def __init__(self):
        self.insight_cache: Dict[str, List[str]] = {}

    # ── Daily Summary Generator ────────────────────────────────

    def generate_daily_summary(self, entries: Dict, profile: Optional[MomProfile] = None) -> DailySummary:
        """Generate a comprehensive daily summary with insights."""
        baby_sleep: List[BabySleepEntry] = entries.get("baby_sleep", [])
        mom_sleep: List[MomSleepEntry] = entries.get("mom_sleep", [])
        feeds: List[FeedEntry] = entries.get("feeds", [])
        meals: List[MealEntry] = entries.get("meals", [])
        moods: List[MoodEntry] = entries.get("moods", [])

        # Calculate totals
        mom_sleep_hrs = sum(e.duration_minutes or 0 for e in mom_sleep) / 60
        baby_sleep_hrs = sum(e.duration_minutes or 0 for e in baby_sleep) / 60
        water_ml = sum(e.water_ml for e in meals)

        avg_mood = None
        avg_energy = None
        if moods:
            mood_scores = {"great": 5, "good": 4, "okay": 3, "low": 2, "struggling": 1}
            avg_mood = sum(mood_scores.get(m.mood.value, 3) for m in moods) / len(moods)
            avg_energy = sum(m.energy_level for m in moods) / len(moods)

        # Generate insights & alerts
        insights = self._generate_insights(mom_sleep_hrs, baby_sleep_hrs, len(feeds),
                                           len(meals), water_ml, moods, mom_sleep, baby_sleep, profile)
        alerts = self._generate_alerts(mom_sleep_hrs, len(meals), water_ml, moods, profile)

        return DailySummary(
            date=datetime.now(),
            mom_total_sleep_hrs=round(mom_sleep_hrs, 1),
            baby_total_sleep_hrs=round(baby_sleep_hrs, 1),
            total_feeds=len(feeds),
            mom_meals_count=len(meals),
            mom_water_ml=water_ml,
            avg_mood=round(avg_mood, 1) if avg_mood else None,
            avg_energy=round(avg_energy, 1) if avg_energy else None,
            insights=insights,
            alerts=alerts,
            encouragement=random.choice(ENCOURAGEMENTS),
        )

    # ── Insight Generation ─────────────────────────────────────

    def _generate_insights(self, mom_sleep: float, baby_sleep: float,
                           feed_count: int, meal_count: int, water_ml: float,
                           moods: List[MoodEntry], mom_sleep_entries: List[MomSleepEntry],
                           baby_sleep_entries: List[BabySleepEntry],
                           profile: Optional[MomProfile]) -> List[str]:
        insights = []

        # Sleep insights
        if mom_sleep > 0:
            if mom_sleep < 4:
                insights.append(f"😴 You got only {mom_sleep:.1f}hrs of sleep. That's really tough. "
                               f"Can you squeeze in a nap when baby sleeps?")
            elif mom_sleep < 6:
                insights.append(f"😴 You got {mom_sleep:.1f}hrs of sleep — below the recommended 7-9hrs. "
                               f"Even 20-min power naps help!")
            elif mom_sleep >= 7:
                insights.append(f"🌟 Great job getting {mom_sleep:.1f}hrs of sleep! That's wonderful for recovery.")

        # Sleep quality analysis
        if mom_sleep_entries:
            interruptions = sum(e.interruptions for e in mom_sleep_entries)
            if interruptions > 3:
                insights.append(f"Your sleep was interrupted {interruptions} times. "
                               f"Fragmented sleep hits harder than short sleep. "
                               f"Can your partner handle one nighttime wakeup?")

        # Baby sleep patterns
        if baby_sleep_entries:
            naps = [e for e in baby_sleep_entries if e.is_nap]
            night_sleep = [e for e in baby_sleep_entries if not e.is_nap]
            if naps:
                avg_nap = sum(e.duration_minutes or 0 for e in naps) / len(naps)
                insights.append(f"👶 Baby had {len(naps)} nap(s) today, averaging {avg_nap:.0f} minutes each.")

        # Feed insights
        if feed_count > 0:
            insights.append(f"🍼 {feed_count} feeds logged today. "
                           f"{'Right on track!' if 8 <= feed_count <= 12 else 'Newborns typically need 8-12 feeds/day.'}")

        # Nutrition insights
        if meal_count == 0:
            insights.append(random.choice(MEAL_NUDGES))
        elif meal_count < 3:
            insights.append(f"🍽️ Only {meal_count} meal(s) logged. Try to eat 3 meals + snacks. "
                           f"Your body needs ~500 extra calories while breastfeeding!")
        else:
            insights.append(f"🍽️ {meal_count} meals logged — wonderful! Nourishing yourself nourishes baby too.")

        # Hydration
        if water_ml < 500:
            insights.append(random.choice(HYDRATION_NUDGES))
        elif water_ml >= 2000:
            insights.append(f"💧 {water_ml:.0f}ml of water today — excellent hydration! Keep it up!")

        # Mood correlation insights
        if moods and mom_sleep > 0:
            mood_scores = {"great": 5, "good": 4, "okay": 3, "low": 2, "struggling": 1}
            avg_mood_score = sum(mood_scores.get(m.mood.value, 3) for m in moods) / len(moods)

            if avg_mood_score <= 2 and mom_sleep < 5:
                insights.append("📊 I notice your mood dips when sleep is low. "
                               "This is SO normal. Sleep and mood are deeply connected postpartum.")
            elif avg_mood_score >= 4:
                insights.append("📊 Your mood is looking good today! 🌸 Notice what helped — "
                               "it might be a pattern worth repeating.")

        # Anxiety check
        high_anxiety = [m for m in moods if m.anxiety_level >= 4]
        if high_anxiety:
            insights.append("💛 I notice your anxiety has been high. Remember: intrusive thoughts are common "
                           "postpartum and don't make you a bad mom. If they're persistent, talking to someone helps.")

        # Bonding insights
        low_bonding = [m for m in moods if m.bonding_feeling <= 2]
        if low_bonding:
            insights.append("🤱 If bonding feels hard right now, that's more common than anyone talks about. "
                           "It doesn't mean anything is wrong with you. The bond grows — give yourself grace.")

        # Weeks postpartum context
        if profile and profile.weeks_postpartum is not None:
            weeks = profile.weeks_postpartum
            if weeks <= 2:
                insights.append(f"📅 Week {weeks}: Your body is still healing from birth. "
                               f"Rest is literally medicine right now.")
            elif weeks <= 6:
                insights.append(f"📅 Week {weeks}: The 'fourth trimester' is real. "
                               f"Give yourself the same grace you'd give a friend.")
            elif weeks <= 12:
                insights.append(f"📅 Week {weeks}: You're in the thick of it. "
                               f"This IS the hardest part. It does get easier. 💜")

        return insights

    # ── Alert Generation ───────────────────────────────────────

    def _generate_alerts(self, mom_sleep: float, meal_count: int,
                         water_ml: float, moods: List[MoodEntry],
                         profile: Optional[MomProfile]) -> List[str]:
        alerts = []

        # Critical sleep deprivation
        if 0 < mom_sleep < 3:
            alerts.append("🚨 CRITICAL: Less than 3 hours of sleep. Please ask someone for help today. "
                         "Sleep deprivation this severe affects your safety and baby's safety.")

        # Mood crisis
        struggling_moods = [m for m in moods if m.mood == MoodLevel.STRUGGLING]
        if len(struggling_moods) >= 2:
            alerts.append("🚨 You've been struggling today. Please reach out to someone you trust. "
                         "Postpartum Support International Helpline: 1-800-944-4773 (call or text)")

        # High anxiety + low sleep combo
        high_anxiety = [m for m in moods if m.anxiety_level >= 4]
        if high_anxiety and mom_sleep < 4:
            alerts.append("⚠️ High anxiety + low sleep is a tough combination. "
                         "This is your body sending signals. Please talk to your doctor if this persists.")

        # No food logged by afternoon
        hour = datetime.now().hour
        if hour >= 14 and meal_count == 0:
            alerts.append("⚠️ It's afternoon and no meals logged. Please eat something, even small. "
                         "Your body and baby need you fueled.")

        # Severe dehydration
        if hour >= 16 and water_ml < 250:
            alerts.append("⚠️ Very low water intake today. Dehydration can worsen fatigue and reduce milk supply.")

        return alerts

    # ── Pattern Analysis (Multi-day) ───────────────────────────

    def analyze_weekly_patterns(self, daily_data: List[Dict]) -> Dict:
        """Analyze patterns over multiple days."""
        patterns = {
            "sleep_trend": [],
            "mood_trend": [],
            "feed_consistency": [],
            "concerns": [],
            "wins": [],
        }

        mood_scores = {"great": 5, "good": 4, "okay": 3, "low": 2, "struggling": 1}
        total_sleep_hrs = []
        total_moods = []

        for day in daily_data:
            entries = day.get("entries", {})

            # Sleep
            mom_sleep = entries.get("mom_sleep", [])
            day_sleep = sum(e.duration_minutes or 0 for e in mom_sleep) / 60
            total_sleep_hrs.append(day_sleep)
            patterns["sleep_trend"].append({"date": day["date"], "hours": round(day_sleep, 1)})

            # Mood
            moods = entries.get("moods", [])
            if moods:
                avg = sum(mood_scores.get(m.mood.value, 3) for m in moods) / len(moods)
                total_moods.append(avg)
                patterns["mood_trend"].append({"date": day["date"], "score": round(avg, 1)})

            # Feeds
            feeds = entries.get("feeds", [])
            patterns["feed_consistency"].append({"date": day["date"], "count": len(feeds)})

        # Identify concerns
        if total_sleep_hrs and max(total_sleep_hrs) < 5:
            patterns["concerns"].append(
                "Your sleep has been consistently under 5 hours this week. "
                "This level of sleep deprivation is a risk factor for PPD. "
                "Please talk to your partner, family, or doctor about getting more rest."
            )

        if total_moods and sum(1 for m in total_moods if m <= 2) >= 3:
            patterns["concerns"].append(
                "Your mood has been low for 3+ days this week. "
                "This might be more than 'baby blues.' Consider taking the EPDS screening "
                "and sharing results with your healthcare provider. 💜"
            )

        # Identify wins
        if total_sleep_hrs and any(s >= 7 for s in total_sleep_hrs):
            patterns["wins"].append("🌟 You had at least one night with 7+ hours of sleep this week!")

        if total_moods and any(m >= 4 for m in total_moods):
            patterns["wins"].append("🌟 You had good mood days this week! Notice what made those days different.")

        return patterns

    # ── EPDS Interpretation ────────────────────────────────────

    def interpret_epds(self, screening) -> Dict:
        """Interpret EPDS screening results with compassionate guidance."""
        result = {
            "score": screening.total_score,
            "risk_level": screening.risk_level,
            "has_self_harm_risk": screening.has_self_harm_risk,
            "interpretation": "",
            "recommendation": "",
        }

        if screening.has_self_harm_risk:
            result["interpretation"] = (
                "💜 I see you've had thoughts of self-harm. These thoughts are more common "
                "than people talk about, and they don't make you a bad person or mom. "
                "But please, PLEASE reach out to someone right now."
            )
            result["recommendation"] = (
                "🆘 IMMEDIATE: Call Postpartum Support International: 1-800-944-4773\n"
                "📱 Text HOME to 741741 (Crisis Text Line)\n"
                "🏥 Contact your doctor or midwife TODAY\n"
                "💛 Tell someone you trust how you're feeling"
            )
        elif screening.risk_level == "high":
            result["interpretation"] = (
                f"Your score is {screening.total_score}/30, which suggests you may be "
                f"experiencing significant postpartum depression symptoms. "
                f"This is NOT your fault. PPD is a medical condition, not a character flaw."
            )
            result["recommendation"] = (
                "📞 Please schedule an appointment with your doctor or midwife this week.\n"
                "💬 Share this screening result with them.\n"
                "🤝 Postpartum Support International: 1-800-944-4773\n"
                "💜 Treatment works. You WILL feel like yourself again."
            )
        elif screening.risk_level == "moderate":
            result["interpretation"] = (
                f"Your score is {screening.total_score}/30, which suggests some depressive "
                f"symptoms. This is in the 'keep an eye on it' range."
            )
            result["recommendation"] = (
                "📋 Retake this screening in 1-2 weeks.\n"
                "💬 Mention how you're feeling at your next doctor visit.\n"
                "🤝 Lean on your support system — you don't have to do this alone.\n"
                "🌸 Prioritize sleep, nutrition, and even small moments of self-care."
            )
        else:
            result["interpretation"] = (
                f"Your score is {screening.total_score}/30, which is in the normal range. "
                f"That's reassuring! But remember, it's normal for feelings to fluctuate."
            )
            result["recommendation"] = (
                "📋 Retake this screening every 2-4 weeks during the first year.\n"
                "💬 Keep tracking your mood — you're doing great!\n"
                "🌸 Continue taking care of yourself, mama."
            )

        return result

    # ── Companion Responses ────────────────────────────────────

    def get_encouragement(self) -> str:
        return random.choice(ENCOURAGEMENTS)

    def get_sleep_sympathy(self) -> str:
        return random.choice(SLEEP_SYMPATHY)

    def get_hydration_nudge(self) -> str:
        return random.choice(HYDRATION_NUDGES)

    def get_meal_nudge(self) -> str:
        return random.choice(MEAL_NUDGES)
