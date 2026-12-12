"""
🌸 MamaCare Affirmations Engine
Hundreds of warm, postpartum-specific affirmations.
Categorized by what mama needs to hear right now.
"""

import random
from datetime import datetime

# ── General Encouragement ───────────────────────────────────────

GENERAL = [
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
    "Take 5 minutes just for you today. You deserve it, mama.",
    "You are the entire world to someone tiny. That's extraordinary. 🌍",
    "Your body grew a human. Your heart grew even bigger. Give yourself credit.",
    "There is no manual for this. You're writing your own. And it's beautiful.",
    "Even on the hard days, you show up. That's what heroes do. 💪",
    "The fact that you worry about being a good mom? That means you already are.",
    "You don't have to enjoy every moment to be grateful for your baby.",
    "Motherhood isn't about having it together. It's about showing up with love.",
    "Your baby chose YOU. Out of all the mamas in the world. 💜",
    "Some days the greatest accomplishment is keeping everyone alive. That counts.",
    "You are more resilient than you know. This season will pass.",
    "It's okay to put the baby down and breathe. You need oxygen too.",
    "Nobody sees the midnight feeds, the 3am tears, the silent sacrifices. But I do. 💜",
    "You're doing hard things with grace, even when it doesn't feel graceful.",
    "Your love is not measured by how clean the house is.",
    "Comparison is the thief of joy. Your journey is yours. It's enough.",
]

# ── Sleep Deprivation Affirmations ──────────────────────────────

SLEEP_DEPRIVED = [
    "I see you're running on very little sleep. You're tougher than you think. 💪",
    "Sleep debt is real and hard. Can someone take the baby for even 30 minutes today?",
    "You're in the trenches right now. This phase WILL pass. Hang in there, mama. 🌙",
    "Even superheroes need rest. Please nap when baby naps today.",
    "Your body is doing incredible things on so little sleep. Be gentle with yourself.",
    "Broken sleep is harder than no sleep. You're running a marathon at sprint pace.",
    "Tonight might be hard. But tomorrow, the sun rises again. 🌅",
    "If you can't sleep when baby sleeps, at least rest. Close your eyes. Breathe.",
    "You are not a machine. You are allowed to be tired. You are allowed to need help.",
    "Every interrupted night is an investment in your baby's trust. They know you'll come.",
    "The 4am version of you is still an amazing mom. Exhaustion doesn't change that.",
    "This too shall pass. One day you'll sleep through the night and miss these cuddles. (Maybe. 😅)",
    "Your sleep matters. Not just for you — for baby too. A rested mama is the best gift.",
    "Three words: Accept. All. Help. Someone wants to hold the baby. Let them. 💜",
    "You don't get a medal for doing it all alone. You get burnout. Please ask for help.",
]

# ── Feeding Time Affirmations ───────────────────────────────────

FEEDING = [
    "Fed is best. However you feed your baby, you're doing it right. 🍼",
    "Breastfeeding is hard. Bottle feeding is hard. FEEDING A HUMAN is hard. You're amazing.",
    "Every drop of milk — breast or formula — is liquid love.",
    "If breastfeeding hurts, please talk to a lactation consultant. Pain is not normal. 💛",
    "Formula is not failure. It's food. It's love. It's FINE.",
    "Your baby is growing because of YOU. Look at those chunky thighs! 🥰",
    "Cluster feeding doesn't mean you're not making enough. Baby is building your supply.",
    "It's okay to hate breastfeeding and still do it. It's also okay to stop.",
    "You're not just feeding a baby — you're nourishing a future. 🌟",
    "If you supplemented today, you didn't fail. You fed your baby. Full stop.",
    "Nursing at 3am while everyone sleeps? You're a warrior. 💜",
    "Your body knows what to do. Trust it. And trust yourself.",
    "Every single feed is an act of love. Even the ones you do half asleep.",
    "It gets easier. The first weeks are the hardest. You're almost through.",
    "Nobody should ever make you feel guilty about how you feed YOUR baby.",
]

# ── Mood & Emotional Support ───────────────────────────────────

EMOTIONAL = [
    "Your feelings are valid. ALL of them. Even the messy ones.",
    "Crying doesn't mean you're weak. It means you're human. 💧",
    "The 'baby blues' are real and common. But if they last, please talk to someone.",
    "It's normal to feel joy and grief at the same time. Motherhood is complicated.",
    "You are allowed to mourn the life you had before. That doesn't mean you don't love your baby.",
    "Intrusive thoughts are terrifyingly common postpartum. Having them doesn't make you dangerous.",
    "If the darkness feels heavy, reach for the light. Call someone. Text someone. You're not alone.",
    "Rage is a symptom of postpartum depression nobody talks about. If you're angry, it's not your fault.",
    "You don't have to perform happiness. It's okay to say 'I'm not okay.'",
    "Your mental health is not a luxury — it's a necessity. For you AND baby.",
    "The bravest thing you can do today is be honest about how you feel.",
    "Postpartum anxiety is just as real as postpartum depression. Your worries deserve attention.",
    "It's okay if you don't feel an instant bond. Love grows. Give it time. 🌱",
    "You are not broken. You are healing. Healing is not linear.",
    "If everyone around you says 'you should be happy' and you're not — that's a them problem, not a you problem.",
    "Some days you'll feel like supermom. Some days you'll cry in the shower. Both are valid.",
    "The mom guilt? Put it down. It's heavy and it's not yours to carry.",
    "You deserve the same compassion you give your baby. Talk to yourself like you'd talk to them.",
    "Hard days don't make bad moms. They make human moms.",
    "If you're reading this at rock bottom — the only way now is up. And I'm here for the climb. 💜",
]

# ── Self-Care Reminders ─────────────────────────────────────────

SELF_CARE = [
    "When did you last drink water? Go grab a glass. I'll wait. 💧",
    "Have you eaten today? You can't pour from an empty cup, mama.",
    "5 deep breaths. Right now. In for 4, hold for 4, out for 4. Go. 🫁",
    "Step outside for 60 seconds. Fresh air is medicine.",
    "Put your phone down after reading this and close your eyes for 2 minutes.",
    "You are allowed to take a shower longer than 3 minutes. The baby will be fine.",
    "Call a friend today. Not to talk about the baby — to talk about YOU.",
    "Your body just performed a miracle. Treat it with kindness, not criticism.",
    "Eat something green today. Your body is rebuilding. Help it out. 🥗",
    "If someone offers to help — say YES. That's not weakness, that's wisdom.",
    "Take your vitamins. Drink your water. Eat your food. You matter too.",
    "It's okay to watch TV while feeding the baby. You don't have to gaze lovingly every time.",
    "Order food. Skip the cooking. No guilt. Fed mama = fed baby.",
    "15 minutes of sunshine can change your whole mood. Try it today. ☀️",
    "You don't need to 'bounce back.' You need to heal. Those are different things.",
    "Put on real clothes today. Even just a fresh t-shirt. Small wins matter.",
    "Brush your teeth. Wash your face. These tiny acts of self-care add up.",
    "You are not selfish for wanting time alone. You are human.",
    "Let the laundry sit. Cuddle the baby. Or cuddle yourself. Both are productive.",
    "Schedule a postpartum checkup for YOURSELF. Not just baby's appointments.",
]

# ── Partner & Support System ────────────────────────────────────

SUPPORT = [
    "Have you told your partner how you REALLY feel today? They want to help. Let them.",
    "It's not 'helping' when your partner does childcare — it's PARENTING. Expect it.",
    "You don't have to do everything alone to prove you're a good mom.",
    "If your village is small, build one. Online communities count. 🏘️",
    "Accept the meal train. Accept the help. Accept the love. You've earned it.",
    "If someone says 'let me know if you need anything' — TELL THEM. They mean it.",
    "Your mom friends understand. Text them at 3am. They're probably awake too.",
    "It takes a village, and asking for help is how you build one.",
    "Your partner can't read your mind. Use your words, even when you're tired.",
    "Solo parenting a whole day? You're a superhero. Order takeout. No apologies.",
]

# ── Body & Recovery ─────────────────────────────────────────────

BODY_RECOVERY = [
    "Your body grew bones, organs, and a whole new PERSON. It deserves awe, not criticism.",
    "Stretch marks are lightning bolts. You're basically a superhero. ⚡",
    "Recovery is not a race. Week 2 or week 20 — your body heals on its own timeline.",
    "If something doesn't feel right physically, CALL YOUR DOCTOR. Trust your instincts.",
    "Your belly is soft because it was a home. The most important home in the world. 🏠",
    "Pelvic floor exercises. Do them. Future you will thank present you.",
    "Weight loss can wait. Healing cannot. Prioritize recovery.",
    "Your body is different now. Not worse. Not broken. DIFFERENT. And still beautiful.",
    "Hair falling out? It's temporary. Your body is adjusting. You're still gorgeous.",
    "Be patient with your body. It spent 9 months creating life. Give it at least that long to recover.",
]

# ── Milestone Celebrations ──────────────────────────────────────

MILESTONES = {
    1: "🎉 Week 1! You're brand new at this and you're DOING IT. The hardest week is almost over.",
    2: "🎉 Week 2! You survived the first week. That alone is extraordinary. 💜",
    3: "🎉 Week 3! Growth spurt time. It's not you — baby's just hungry. You're doing great.",
    4: "🎉 One whole month! 🎂 You've kept a human alive for 30 days. CELEBRATE.",
    6: "🎉 6 weeks! If you're breastfeeding, it usually gets easier right about now. Hang on!",
    8: "🎉 2 months! Baby might be smiling now. That smile? That's because of YOUR love.",
    10: "🎉 10 weeks! You're in the thick of it. This IS the hardest part. It does get easier. 💜",
    12: "🎉 3 months! The 'fourth trimester' is ending. Things start clicking into place. 🌟",
    16: "🎉 4 months! Sleep regression might hit. It's temporary. YOU are permanent. 💪",
    20: "🎉 5 months! Look how far you've come. That tiny newborn is now a chunky baby. Because of YOU.",
    24: "🎉 6 months! HALF A YEAR. You are amazing. Seriously. Take a moment to be proud. 🌸",
    36: "🎉 9 months! Baby has been outside as long as inside. Look at this beautiful life you built.",
    48: "🎉 ONE YEAR! 🎂🎉🥳 You did it, mama. Through the tears, the sleepless nights, the doubt — you did it. You are extraordinary. 💜",
}

# ── Time-of-Day Affirmations ───────────────────────────────────

MORNING = [
    "Good morning, mama. ☀️ Today is a new page. You get to write it however you want.",
    "Rise and shine (or just rise — shine is optional today). 🌅",
    "New day, new chances. Even if yesterday was hard, today is fresh.",
    "Morning, beautiful. First task: drink water. Second task: be kind to yourself.",
    "The sun came up. So did you. That's enough for now. ☀️",
]

AFTERNOON = [
    "Afternoon check-in: Have you eaten? Have you rested? Have you been kind to yourself? 💛",
    "Halfway through the day! You're doing better than you think.",
    "If the morning was rough, the afternoon is a reset. Take a breath.",
    "Quick reminder: you are someone's entire world right now. 🌍",
    "The afternoon slump is real. Snack, hydrate, and forgive yourself for the messy house.",
]

EVENING = [
    "You made it through another day. That's not nothing — that's EVERYTHING. 🌙",
    "Evening, mama. Whatever today looked like, you showed up. That matters.",
    "The night shift is hard. But you're not alone. Thousands of moms are up with you right now.",
    "Before bed, name one thing you did well today. Even 'kept baby alive' counts. 💜",
    "Sweet dreams, mama. Tomorrow is another chance. Tonight, just rest.",
]

LATE_NIGHT = [
    "3am and feeding? You're a warrior. This too shall pass. 🌙",
    "The whole world is sleeping. But you're here, loving your baby. That's magic.",
    "Late night feeds feel endless. But one day, you'll miss this quiet closeness.",
    "It's dark outside, but you're someone's light right now. ✨",
    "If you're awake reading this — you're not alone. I'm here. Other mamas are here. 💜",
    "The witching hour is real. You're not doing anything wrong. Baby is just being a baby.",
    "One more feed. One more diaper. One more rock. You CAN do this.",
    "The night feels long, but morning always comes. And you'll still be amazing when it does.",
]

# ── Indian / South Asian Cultural Affirmations ─────────────────

DESI_MOM = [
    "Ignore the aunties who say 'hamare zamane mein...' Your baby, your rules. 🙏",
    "You don't need to drink haldi doodh to be a good mom (but it doesn't hurt 😄).",
    "Whether you're doing confinement traditions or not — both are valid. Your body, your choice.",
    "Your mother-in-law's advice comes from love. Take what helps, leave what doesn't. 💜",
    "Desi moms are the strongest moms. Carrying generations of resilience. 🌸",
    "It's okay if your baby doesn't look like the fair & lovely ad. They're perfect. 🥰",
    "You can be modern AND traditional. You can use an app AND do japa. Both are mama.",
    "No, you don't need to have a boy to be 'complete.' Your baby is complete. Period.",
    "Taking rest isn't lazy — it's what your nani would want for you. 💛",
    "Your idli, dosa, rasam — that's superfoods. You're feeding yourself AND baby like royalty. 🍚",
]


class AffirmationEngine:
    """Serves up the right affirmation at the right time."""

    def get_affirmation(self, context: str = "general") -> str:
        """Get an affirmation based on context."""
        pools = {
            "general": GENERAL,
            "sleep": SLEEP_DEPRIVED,
            "feeding": FEEDING,
            "emotional": EMOTIONAL,
            "self_care": SELF_CARE,
            "support": SUPPORT,
            "body": BODY_RECOVERY,
            "desi": DESI_MOM,
        }
        pool = pools.get(context, GENERAL)
        return random.choice(pool)

    def get_time_based(self) -> str:
        """Get affirmation based on time of day."""
        hour = datetime.now().hour
        if 0 <= hour < 5:
            return random.choice(LATE_NIGHT)
        elif 5 <= hour < 12:
            return random.choice(MORNING)
        elif 12 <= hour < 17:
            return random.choice(AFTERNOON)
        elif 17 <= hour < 21:
            return random.choice(EVENING)
        else:
            return random.choice(LATE_NIGHT)

    def get_milestone(self, weeks: int) -> str:
        """Get milestone affirmation if applicable."""
        if weeks in MILESTONES:
            return MILESTONES[weeks]
        # Find closest milestone
        past_milestones = [w for w in MILESTONES.keys() if w <= weeks]
        if past_milestones:
            closest = max(past_milestones)
            return MILESTONES[closest]
        return random.choice(GENERAL)

    def get_random_mix(self, count: int = 3) -> list:
        """Get a mix of affirmations from different categories."""
        all_pools = [GENERAL, SLEEP_DEPRIVED, FEEDING, EMOTIONAL, SELF_CARE,
                     SUPPORT, BODY_RECOVERY, DESI_MOM]
        selected = []
        pools_used = random.sample(all_pools, min(count, len(all_pools)))
        for pool in pools_used:
            selected.append(random.choice(pool))
        return selected

    def get_all_count(self) -> int:
        """Total number of unique affirmations."""
        all_lists = [GENERAL, SLEEP_DEPRIVED, FEEDING, EMOTIONAL, SELF_CARE,
                     SUPPORT, BODY_RECOVERY, DESI_MOM, MORNING, AFTERNOON,
                     EVENING, LATE_NIGHT]
        return sum(len(l) for l in all_lists)
