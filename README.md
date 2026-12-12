# 🤱 MamaCare — Your Postpartum Wellness Companion

> *"You're doing amazing, mama. Let me help you take care of yourself too."*

## 🌸 What is MamaCare?

MamaCare is an AI-powered postpartum wellness companion designed to be a **warm, non-judgmental friend** for new mothers. It tracks baby sleep, mother's sleep, feeding times, meals and hydration — then provides **personalized insights** and trend analysis to help moms recognize patterns, prioritize self-care, and catch early signs of postpartum depression.

## 🎯 Why MamaCare?

- **1 in 7 mothers** experience postpartum depression (PPD)
- Sleep deprivation is the #1 trigger for PPD episodes
- New moms often forget to eat, hydrate, or track their own wellbeing
- Existing baby trackers focus on the baby — **nobody tracks the mom**
- Early intervention can prevent PPD from escalating

## 💡 Features

| Feature | Description |
|---------|-------------|
| 👶 Baby Sleep Tracker | Log naps & night sleep with duration |
| 😴 Mom Sleep Tracker | Track sleep quality, interruptions & sleep debt |
| 🍼 Feeding Log | Breast (L/R), bottle, formula, solids with daily targets |
| 🍽️ Meal & Hydration | Track meals + water intake with progress toward 2500ml goal |
| 💜 Mood Check-in | 5-level mood + energy + anxiety + bonding scores |
| 📈 Trends & Charts | Beautiful visual trends for sleep, mood, feeds, hydration + sleep↔mood correlation |
| 📋 EPDS Screening | Gold-standard PPD screening with score history tracking |
| 🌸 153 Affirmations | 8 categories: General, Sleep, Feeding, Emotional, Self-Care, Support, Body Recovery, Desi Mom |
| ⚠️ Smart Alerts | Flags critical sleep deprivation, PPD risk, nutrition gaps |
| 🆘 Crisis Support | Immediate helpline info when self-harm is mentioned |
| 💾 Data Persistence | All data saved locally — tracks history over days and weeks |
| ⌚ Wearable-Ready | Architecture ready for smartwatch + baby monitor integration |

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/Dharini-MernStack/mamacare-agent.git
cd mamacare-agent

# Install dependencies
pip install -r requirements.txt

# Run the web app
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────┐
│                 MamaCare Agent                     │
├──────────┬──────────┬──────────┬─────────────────┤
│  Sleep   │  Feed    │  Meal    │  Mood & EPDS    │
│  Tracker │  Tracker │  Tracker │  Monitor        │
├──────────┴──────────┴──────────┴─────────────────┤
│          AI Insight Engine                         │
│  • Pattern recognition (sleep ↔ mood)             │
│  • Anomaly detection (PPD risk signals)           │
│  • Personalized nudges & encouragement            │
├──────────────────────────────────────────────────┤
│        Streamlit Web Interface                     │
│  • Dashboard with daily metrics                   │
│  • Interactive charts & trend analysis            │
│  • 153 categorized affirmations                   │
├──────────────────────────────────────────────────┤
│      Wearable Sync Layer (Future)                 │
│  • Smartwatch + baby monitor integration          │
│  • Real-time data streaming                       │
├──────────────────────────────────────────────────┤
│    Local-First Data Storage (Privacy)             │
└──────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
mamacare-agent/
├── app.py                    # Streamlit web app (main entry)
├── requirements.txt
├── src/
│   ├── affirmations.py       # 153 affirmations in 8 categories
│   ├── models.py             # Data models (Pydantic)
│   ├── tracker.py            # Core tracking engine
│   ├── insights.py           # AI insight engine
│   ├── companion.py          # Conversational CLI companion
│   ├── wearable.py           # Wearable device sync layer
│   └── main.py               # CLI entry point
├── tests/
│   └── test_mamacare.py      # Test suite
├── data/                     # Local data storage
└── .streamlit/config.toml    # Theme config
```

## 🌸 Affirmation Categories

- 💜 **General Love** — "Your baby doesn't need a perfect mom. They just need YOU."
- 😴 **Sleep Deprived** — "You're in the trenches. This phase WILL pass."
- 🍼 **Feeding Struggles** — "Fed is best. However you feed your baby, you're doing it right."
- 💛 **Emotional Support** — "Your feelings are valid. ALL of them."
- 🧘 **Self-Care** — "You can't pour from an empty cup, mama."
- 🤝 **Support System** — "It takes a village. Asking for help is how you build one."
- 💪 **Body Recovery** — "Your body grew a human. It deserves awe, not criticism."
- 🇮🇳 **Desi Mom** — "Desi moms are the strongest moms. Carrying generations of resilience."

## 🔮 Roadmap

- [ ] Mobile-responsive PWA
- [ ] Apple Watch + Fitbit integration
- [ ] Partner companion app
- [ ] Multi-language support
- [ ] LLM-powered conversational chat
- [ ] Community features — connect moms with similar experiences

---

*Made with 💜 for every mom who needs to hear: "You're not alone."*
