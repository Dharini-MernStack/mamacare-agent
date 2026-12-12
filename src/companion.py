"""
MamaCare Companion — The conversational AI friend for new moms.
Warm, empathetic, never clinical. Like texting your most understanding friend
who also happens to know a lot about postpartum health.
"""

from datetime import datetime
from typing import Optional, Dict, List
from tracker import MamaCareTracker
from insights import InsightEngine


class MamaCareCompanion:
    """
    The friendly face of MamaCare.
    Processes natural language-ish commands and responds with warmth.
    """

    def __init__(self):
        self.tracker = MamaCareTracker()
        self.engine = InsightEngine()
        self.conversation_history: List[Dict] = []

    # ── Command Router ─────────────────────────────────────────

    def process(self, user_input: str) -> str:
        """Process user input and return a friendly response."""
        text = user_input.strip().lower()
        self.conversation_history.append({"role": "mom", "text": user_input, "time": datetime.now().isoformat()})

        # Greeting
        if text in ["hi", "hello", "hey", "hey mama"]:
            return self._greet()

        # Profile setup
        if text.startswith("setup") or text.startswith("my name"):
            return self._guide_setup()

        # Baby sleep
        if "baby" in text and ("sleep" in text or "nap" in text or "sleeping" in text):
            if "start" in text or "fell asleep" in text or "down" in text:
                is_nap = "nap" in text
                entry = self.tracker.start_baby_sleep(is_nap=is_nap)
                baby = self._baby_name()
                return (f"🍼 Got it! {baby} is sleeping {'(nap)' if is_nap else '(night)'} — "
                        f"timer started at {entry.start_time.strftime('%I:%M %p')}.\n"
                        f"💜 This is YOUR time too, mama. Rest if you can!")
            elif "woke" in text or "stop" in text or "awake" in text or "up" in text:
                entry = self.tracker.stop_baby_sleep()
                if entry:
                    baby = self._baby_name()
                    return (f"👶 {baby} is awake! They slept for {entry.duration_minutes:.0f} minutes.\n"
                            f"Did you get any rest too?")
                return f"I don't have an active baby sleep timer running. Want to log a past sleep?"

        # Mom sleep
        if ("my sleep" in text or "i slept" in text or "going to sleep" in text
            or ("mom" in text and "sleep" in text) or "i'm sleeping" in text):
            if "going" in text or "start" in text or "i'm sleeping" in text:
                entry = self.tracker.start_mom_sleep()
                return (f"🌙 Sweet dreams, mama! Sleep timer started at {entry.start_time.strftime('%I:%M %p')}.\n"
                        f"You deserve this rest. I'll be here when you wake up. 💜")
            elif "woke" in text or "stop" in text or "awake" in text or "up" in text:
                entry = self.tracker.stop_mom_sleep()
                if entry:
                    hrs = (entry.duration_minutes or 0) / 60
                    return (f"☀️ Good morning, mama! You slept for {entry.duration_minutes:.0f} minutes ({hrs:.1f} hrs).\n"
                            f"{'Great rest!' if hrs >= 3 else 'That was short — try to nap when baby naps today. 💛'}")
                return "No active sleep timer found. Want to log your sleep manually?"

        # Feed
        if "feed" in text or "fed" in text or "nursing" in text or "bottle" in text or "breastf" in text:
            return self._handle_feed(text)

        # Meal
        if any(w in text for w in ["ate", "eaten", "meal", "breakfast", "lunch", "dinner", "snack", "food"]):
            return self._handle_meal(text)

        # Water
        if "water" in text or "drink" in text or "hydrat" in text:
            return self._handle_water(text)

        # Mood
        if any(w in text for w in ["feeling", "mood", "feel", "sad", "happy", "anxious",
                                    "overwhelmed", "tired", "exhausted", "crying", "struggling"]):
            return self._handle_mood(text)

        # Summary / insights
        if any(w in text for w in ["summary", "how am i", "insights", "today", "dashboard", "report"]):
            return self._get_summary()

        # EPDS
        if "epds" in text or "screening" in text or "depression" in text or "ppd" in text:
            return self._guide_epds()

        # Weekly
        if "week" in text or "pattern" in text or "trend" in text:
            return self._weekly_report()

        # Help
        if "help" in text or "what can" in text or "commands" in text:
            return self._help()

        # Encouragement
        if any(w in text for w in ["encourage", "motivat", "cheer", "hard day", "tough"]):
            return self.engine.get_encouragement()

        # Crisis
        if any(w in text for w in ["harm", "hurt myself", "can't do this", "want to die",
                                    "give up", "not meant to be a mom"]):
            return self._crisis_response()

        # Default — be friendly
        return self._default_response(text)

    # ── Handlers ───────────────────────────────────────────────

    def _greet(self) -> str:
        name = self.tracker.profile.name if self.tracker.profile else "mama"
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good morning"
        elif hour < 17:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"

        if self.tracker.profile:
            baby = self.tracker.profile.baby_name
            weeks = self.tracker.profile.weeks_postpartum or "?"
            return (f"{greeting}, {name}! 💜\n\n"
                    f"How are you and {baby} doing today? (Week {weeks} postpartum)\n\n"
                    f"I'm here to help you track, understand patterns, and take care of yourself.\n"
                    f"Just tell me what's happening — like 'baby fell asleep' or 'I had lunch'.")
        else:
            return (f"{greeting}! 💜 Welcome to MamaCare.\n\n"
                    f"I'm your postpartum wellness companion — think of me as a friend who "
                    f"helps you track everything and reminds you to take care of YOU too.\n\n"
                    f"Let's start with setup! Type 'setup' to tell me about you and your baby.")

    def _guide_setup(self) -> str:
        return ("🌸 Let's set up your profile!\n\n"
                "I'll need a few things. Type them like this:\n\n"
                "  profile: [your name], [baby name], [baby birthday YYYY-MM-DD]\n\n"
                "Example: profile: Sarah, Luna, 2026-11-15\n\n"
                "You can also add a partner name and support contact later.")

    def _handle_feed(self, text: str) -> str:
        # Try to parse feed type
        feed_type = "breast_left"  # default
        duration = None
        amount = None

        if "left" in text:
            feed_type = "breast_left"
        elif "right" in text:
            feed_type = "breast_right"
        elif "formula" in text:
            feed_type = "bottle_formula"
        elif "bottle" in text or "expressed" in text:
            feed_type = "bottle_expressed"
        elif "solid" in text:
            feed_type = "solid_food"

        # Try to extract duration
        import re
        dur_match = re.search(r'(\d+)\s*min', text)
        if dur_match:
            duration = float(dur_match.group(1))

        ml_match = re.search(r'(\d+)\s*ml', text)
        if ml_match:
            amount = float(ml_match.group(1))

        entry = self.tracker.log_feed(feed_type, duration, amount)
        count = self.tracker.get_feed_count_today()
        last = self.tracker.get_last_feed_time()

        baby = self._baby_name()
        response = f"🍼 Feed logged for {baby}! ({feed_type.replace('_', ' ').title()}"
        if duration:
            response += f", {duration:.0f} min"
        if amount:
            response += f", {amount:.0f}ml"
        response += f")\n\n📊 That's feed #{count} today."

        if count >= 8:
            response += " Great feeding rhythm! 🌟"
        elif count >= 4:
            response += " You're doing great, keep it up!"

        response += "\n\n💧 Don't forget to hydrate yourself too, mama!"
        return response

    def _handle_meal(self, text: str) -> str:
        meal_type = "snack"
        for m in ["breakfast", "lunch", "dinner", "snack"]:
            if m in text:
                meal_type = m
                break

        # Extract description (everything after the meal type keyword)
        desc = text
        for keyword in ["ate", "had", "eaten", "meal", meal_type]:
            desc = desc.replace(keyword, "").strip()
        if not desc or len(desc) < 2:
            desc = f"{meal_type} (no details)"

        entry = self.tracker.log_meal(meal_type, desc)
        count = len([e for e in self.tracker.meal_log
                     if e.timestamp.date() == datetime.now().date()])

        response = f"🍽️ {meal_type.title()} logged! "
        if count >= 3:
            response += "That's 3+ meals today — you're nourishing yourself well! 🌟"
        elif count == 2:
            response += "Two meals down! Try to fit in one more and some snacks."
        else:
            response += "Good start! Remember, your body needs fuel to recover and feed baby."

        water = self.tracker.get_mom_water_today()
        if water < 1000:
            response += f"\n\n{self.engine.get_hydration_nudge()}"

        return response

    def _handle_water(self, text: str) -> str:
        import re
        ml_match = re.search(r'(\d+)\s*ml', text)
        cup_match = re.search(r'(\d+)\s*(?:cup|glass)', text)

        water_ml = 0
        if ml_match:
            water_ml = float(ml_match.group(1))
        elif cup_match:
            water_ml = float(cup_match.group(1)) * 250  # ~250ml per cup
        else:
            water_ml = 250  # default: 1 glass

        # Log as a "hydration" entry
        self.tracker.log_meal("hydration", f"Water: {water_ml}ml", water_ml=water_ml)
        total = self.tracker.get_mom_water_today()

        response = f"💧 {water_ml:.0f}ml logged! Total today: {total:.0f}ml\n\n"
        if total >= 2500:
            response += "🌟 Amazing hydration! You're a water champion!"
        elif total >= 2000:
            response += "Great job! You're well-hydrated. 💙"
        elif total >= 1000:
            response += "Good progress! Aim for 2500ml+ while breastfeeding."
        else:
            response += "Keep sipping! Try keeping a water bottle at every spot you sit."

        return response

    def _handle_mood(self, text: str) -> str:
        # Detect mood from text
        mood = "okay"
        energy = 3
        anxiety = 1
        bonding = 3

        if any(w in text for w in ["great", "amazing", "wonderful", "happy", "fantastic"]):
            mood = "great"
            energy = 4
        elif any(w in text for w in ["good", "fine", "alright", "decent", "pretty good"]):
            mood = "good"
            energy = 3
        elif any(w in text for w in ["ok", "meh", "so-so", "alright"]):
            mood = "okay"
            energy = 3
        elif any(w in text for w in ["low", "down", "sad", "blue", "not great", "blah"]):
            mood = "low"
            energy = 2
        elif any(w in text for w in ["struggling", "terrible", "awful", "worst", "can't",
                                      "overwhelm", "exhausted", "crying", "hopeless"]):
            mood = "struggling"
            energy = 1

        if any(w in text for w in ["anxious", "anxiety", "worried", "panick", "scared"]):
            anxiety = 4

        if any(w in text for w in ["tired", "exhausted", "drained", "no energy"]):
            energy = max(1, energy - 1)

        entry = self.tracker.log_mood(mood, energy, anxiety, bonding)

        responses = {
            "great": f"🌟 That's wonderful to hear! Hold onto this feeling. What's making today good?",
            "good": f"🙂 Glad you're doing okay! You're handling this beautifully.",
            "okay": (f"😐 Just okay is perfectly fine. Not every day needs to be great.\n"
                     f"Is there one small thing that could make today a little better?"),
            "low": (f"💜 I'm sorry you're feeling down. That's so valid.\n"
                    f"Low days are part of this journey, but they don't define it.\n"
                    f"Can you tell someone you trust how you're feeling today?"),
            "struggling": (f"💛 Oh mama, I hear you. Struggling doesn't mean failing.\n\n"
                          f"Right now, all you need to do is:\n"
                          f"  1. Breathe. In for 4, hold for 4, out for 4.\n"
                          f"  2. Tell someone. Text your partner, friend, or doctor.\n"
                          f"  3. Be gentle with yourself. This is HARD.\n\n"
                          f"📞 Postpartum Support International: 1-800-944-4773\n"
                          f"📱 Text HOME to 741741 for crisis support\n\n"
                          f"You are not alone. 💜"),
        }

        response = responses.get(mood, "Thank you for sharing how you feel. 💜")

        if anxiety >= 4:
            response += ("\n\n🫂 Anxiety is really common postpartum. "
                        "If it feels like it's taking over, talk to your doctor — "
                        "there are safe, effective treatments even while breastfeeding.")

        return response

    def _get_summary(self) -> str:
        entries = self.tracker.get_today_entries()
        summary = self.engine.generate_daily_summary(entries, self.tracker.profile)

        name = self._mom_name()
        baby = self._baby_name()

        lines = [f"\n📊 Daily Dashboard for {name}", "─" * 42]

        lines.append(f"\n👶 {baby}'s Sleep: {summary.baby_total_sleep_hrs}hrs")
        lines.append(f"😴 Your Sleep:    {summary.mom_total_sleep_hrs}hrs")
        lines.append(f"🍼 Feeds Today:   {summary.total_feeds}")
        lines.append(f"🍽️  Your Meals:    {summary.mom_meals_count}")
        lines.append(f"💧 Water:         {summary.mom_water_ml:.0f}ml")
        if summary.avg_mood:
            mood_emoji = {5: "😊", 4: "🙂", 3: "😐", 2: "😔", 1: "😢"}
            emoji = mood_emoji.get(round(summary.avg_mood), "😐")
            lines.append(f"💜 Mood:          {emoji} ({summary.avg_mood}/5)")
        if summary.avg_energy:
            lines.append(f"⚡ Energy:        {'⚡' * round(summary.avg_energy)} ({summary.avg_energy}/5)")

        if summary.alerts:
            lines.append(f"\n{'⚠️  ALERTS ':=<42}")
            for alert in summary.alerts:
                lines.append(f"  {alert}")

        if summary.insights:
            lines.append(f"\n{'💡 INSIGHTS ':=<42}")
            for insight in summary.insights:
                lines.append(f"  {insight}")

        lines.append(f"\n{'─' * 42}")
        lines.append(f"💜 {summary.encouragement}")

        return "\n".join(lines)

    def _guide_epds(self) -> str:
        return (
            "📋 Edinburgh Postnatal Depression Scale (EPDS)\n"
            "──────────────────────────────────────────\n\n"
            "This is a widely-used screening tool — NOT a diagnosis.\n"
            "Answer based on how you've felt in the PAST 7 DAYS.\n\n"
            "When you're ready, type: epds start\n\n"
            "The 10 questions take about 3 minutes.\n"
            "Your answers are private and stored only on your device.\n\n"
            "💜 Remember: there are no wrong answers, and seeking help is brave."
        )

    def _weekly_report(self) -> str:
        weekly_data = self.tracker.get_last_n_days(7)
        patterns = self.engine.analyze_weekly_patterns(weekly_data)

        lines = ["\n📈 Weekly Pattern Report", "─" * 42]

        # Sleep trend
        if patterns["sleep_trend"]:
            lines.append("\n😴 Sleep Trend (last 7 days):")
            for day in patterns["sleep_trend"]:
                bar = "█" * int(day["hours"]) + "░" * (8 - int(day["hours"]))
                lines.append(f"  {day['date']}: {bar} {day['hours']}h")

        # Mood trend
        if patterns["mood_trend"]:
            lines.append("\n💜 Mood Trend:")
            mood_faces = {5: "😊", 4: "🙂", 3: "😐", 2: "😔", 1: "😢"}
            for day in patterns["mood_trend"]:
                face = mood_faces.get(round(day["score"]), "😐")
                lines.append(f"  {day['date']}: {face} ({day['score']}/5)")

        # Feed consistency
        if patterns["feed_consistency"]:
            lines.append("\n🍼 Feed Consistency:")
            for day in patterns["feed_consistency"]:
                lines.append(f"  {day['date']}: {'🍼' * day['count']} ({day['count']} feeds)")

        # Concerns
        if patterns["concerns"]:
            lines.append(f"\n{'⚠️  CONCERNS ':=<42}")
            for concern in patterns["concerns"]:
                lines.append(f"  {concern}")

        # Wins
        if patterns["wins"]:
            lines.append(f"\n{'🌟 WINS ':=<42}")
            for win in patterns["wins"]:
                lines.append(f"  {win}")

        lines.append(f"\n{'─' * 42}")
        lines.append(f"💜 {self.engine.get_encouragement()}")

        return "\n".join(lines)

    def _help(self) -> str:
        baby = self._baby_name()
        return (
            "🤱 MamaCare — What I Can Help With\n"
            "──────────────────────────────────────────\n\n"
            "👶 BABY SLEEP:\n"
            f"  • 'baby fell asleep' / 'baby nap start'\n"
            f"  • 'baby woke up' / 'baby awake'\n\n"
            "😴 YOUR SLEEP:\n"
            "  • 'going to sleep' / 'i'm sleeping'\n"
            "  • 'i woke up' / 'mom sleep stop'\n\n"
            "🍼 FEEDS:\n"
            "  • 'fed baby left side 15 min'\n"
            "  • 'bottle 120ml formula'\n"
            "  • 'breastfed right 20 min'\n\n"
            "🍽️ YOUR MEALS:\n"
            "  • 'had breakfast oatmeal and fruit'\n"
            "  • 'ate lunch sandwich'\n"
            "  • 'snack yogurt'\n\n"
            "💧 WATER:\n"
            "  • 'water 500ml' / 'drank 2 cups'\n\n"
            "💜 MOOD:\n"
            "  • 'feeling good' / 'feeling low'\n"
            "  • 'anxious today' / 'exhausted'\n\n"
            "📊 INSIGHTS:\n"
            "  • 'summary' / 'how am I doing'\n"
            "  • 'weekly report' / 'patterns'\n\n"
            "📋 SCREENING:\n"
            "  • 'epds' / 'depression screening'\n\n"
            "💜 SUPPORT:\n"
            "  • 'encourage me' / 'hard day'\n"
            "  • 'help' — this menu\n\n"
            "Just talk to me naturally — I'll figure it out! 💜"
        )

    def _crisis_response(self) -> str:
        return (
            "💜💜💜\n\n"
            "I hear you, and I'm so glad you're talking about this.\n"
            "What you're feeling is REAL, and it's NOT your fault.\n\n"
            "Please reach out right now:\n\n"
            "🆘 Postpartum Support International: 1-800-944-4773\n"
            "   (Call or text, available in English & Spanish)\n\n"
            "📱 Crisis Text Line: Text HOME to 741741\n\n"
            "🌍 International Association for Suicide Prevention:\n"
            "   https://www.iasp.info/resources/Crisis_Centres/\n\n"
            "🏥 Or go to your nearest emergency room.\n\n"
            "You are NOT a burden. You are NOT a bad mom.\n"
            "You are a human being who needs support, and that is OKAY.\n\n"
            "💜 I'm here, and people who can help are just a call away."
        )

    def _default_response(self, text: str) -> str:
        # Handle profile setting
        if text.startswith("profile:"):
            parts = [p.strip() for p in text.replace("profile:", "").split(",")]
            if len(parts) >= 3:
                self.tracker.setup_profile(
                    name=parts[0].title(),
                    baby_name=parts[1].title(),
                    baby_dob=parts[2],
                    partner_name=parts[3].title() if len(parts) > 3 else None,
                )
                return (f"🌸 Welcome, {parts[0].title()}! And hello to baby {parts[1].title()}! 💜\n\n"
                        f"Your profile is set up. I'm here for you on this journey.\n"
                        f"Type 'help' to see everything I can do, or just start talking!")

        name = self._mom_name()
        return (f"Hey {name}, I'm not sure I understood that, but I'm here! 💜\n"
                f"Try 'help' to see what I can do, or just tell me what's happening.\n"
                f"Like: 'baby fell asleep', 'I had lunch', or 'feeling tired'.")

    # ── Helpers ────────────────────────────────────────────────

    def _mom_name(self) -> str:
        return self.tracker.profile.name if self.tracker.profile else "mama"

    def _baby_name(self) -> str:
        return self.tracker.profile.baby_name if self.tracker.profile else "baby"
