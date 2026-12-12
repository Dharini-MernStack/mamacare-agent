#!/usr/bin/env python3
"""
🤱 MamaCare — Postpartum Wellness Companion
Streamlit Web App — Track, Trend, Thrive.
"""

import streamlit as st
import json
import os
import sys
import random
from datetime import datetime, timedelta, date
from pathlib import Path
import plotly.graph_objects as go
import plotly.express as px

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from affirmations import AffirmationEngine

AFFIRMATIONS = AffirmationEngine()
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
DATA_FILE = DATA_DIR / "mamacare_data.json"

# ── Page Config ─────────────────────────────────────────────────

st.set_page_config(
    page_title="MamaCare 🤱",
    page_icon="🤱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700&display=swap');

    .stApp { font-family: 'Nunito', sans-serif; }

    .mama-header {
        background: linear-gradient(135deg, #e8b4cb 0%, #c5a3d4 50%, #a8d8ea 100%);
        padding: 2rem; border-radius: 20px; text-align: center; margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    .mama-header h1 { color: white; font-size: 2.5rem; margin: 0; text-shadow: 1px 1px 3px rgba(0,0,0,0.2); }
    .mama-header p { color: white; font-size: 1.1rem; margin: 0.5rem 0 0 0; opacity: 0.95; }

    .affirmation-card {
        background: linear-gradient(135deg, #fce4ec, #f3e5f5);
        padding: 1.5rem; border-radius: 15px; text-align: center;
        font-size: 1.15rem; color: #6a1b6d; margin: 1rem 0;
        border-left: 5px solid #ce93d8; box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }

    .metric-card {
        background: white; padding: 1.2rem; border-radius: 15px;
        text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        border-top: 4px solid #ce93d8;
    }
    .metric-card .number { font-size: 2rem; font-weight: 700; color: #6a1b6d; }
    .metric-card .label { font-size: 0.85rem; color: #888; margin-top: 0.3rem; }

    .alert-box {
        background: #fff3e0; border-left: 5px solid #ff9800;
        padding: 1rem 1.5rem; border-radius: 0 10px 10px 0; margin: 0.5rem 0;
    }
    .insight-box {
        background: #e8f5e9; border-left: 5px solid #66bb6a;
        padding: 1rem 1.5rem; border-radius: 0 10px 10px 0; margin: 0.5rem 0;
    }
    .crisis-box {
        background: #fce4ec; border-left: 5px solid #e91e63;
        padding: 1.5rem; border-radius: 0 10px 10px 0; margin: 1rem 0;
    }

    div[data-testid="stSidebar"] { background: linear-gradient(180deg, #fce4ec 0%, #f3e5f5 100%); }
    .stButton>button {
        background: linear-gradient(135deg, #ce93d8, #ba68c8); color: white;
        border: none; border-radius: 25px; padding: 0.5rem 2rem;
        font-weight: 600; font-size: 1rem;
    }
    .stButton>button:hover { background: linear-gradient(135deg, #ba68c8, #9c27b0); }
</style>
""", unsafe_allow_html=True)


# ── Data Persistence ────────────────────────────────────────────

def load_data() -> dict:
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE) as f:
                return json.load(f)
        except:
            pass
    return {
        "profile": None,
        "baby_sleep": [],
        "mom_sleep": [],
        "feeds": [],
        "meals": [],
        "moods": [],
        "epds": [],
    }


def save_data(data: dict):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)


def get_data():
    if "data" not in st.session_state:
        st.session_state.data = load_data()
    return st.session_state.data


def persist():
    save_data(st.session_state.data)


# ── Helpers ─────────────────────────────────────────────────────

def today_str():
    return date.today().isoformat()


def entries_for_date(data, d):
    """Get all entries for a specific date string."""
    return {
        "baby_sleep": [e for e in data["baby_sleep"] if e.get("date") == d],
        "mom_sleep": [e for e in data["mom_sleep"] if e.get("date") == d],
        "feeds": [e for e in data["feeds"] if e.get("date") == d],
        "meals": [e for e in data["meals"] if e.get("date") == d],
        "moods": [e for e in data["moods"] if e.get("date") == d],
    }


def get_week_dates(n=7):
    return [(date.today() - timedelta(days=i)).isoformat() for i in range(n)]


def weeks_postpartum(baby_dob_str):
    try:
        dob = datetime.strptime(baby_dob_str, "%Y-%m-%d").date()
        return max(0, (date.today() - dob).days // 7)
    except:
        return 0


# ── Header ──────────────────────────────────────────────────────

def render_header():
    data = get_data()
    profile = data.get("profile")
    if profile:
        weeks = weeks_postpartum(profile["baby_dob"])
        st.markdown(f"""
        <div class="mama-header">
            <h1>🤱 MamaCare</h1>
            <p>Hey {profile['mom_name']}! You & {profile['baby_name']} · Week {weeks} postpartum</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="mama-header">
            <h1>🤱 MamaCare</h1>
            <p>Your Postpartum Wellness Companion</p>
        </div>
        """, unsafe_allow_html=True)


# ── Affirmation Banner ──────────────────────────────────────────

def render_affirmation():
    if "current_affirmation" not in st.session_state:
        st.session_state.current_affirmation = AFFIRMATIONS.get_time_based()

    st.markdown(f"""
    <div class="affirmation-card">
        💜 {st.session_state.current_affirmation}
    </div>
    """, unsafe_allow_html=True)

    if st.button("🌸 New Affirmation", key="new_affirm"):
        st.session_state.current_affirmation = AFFIRMATIONS.get_affirmation(
            random.choice(["general", "sleep", "feeding", "emotional", "self_care", "support", "body", "desi"])
        )
        st.rerun()


# ── Onboarding ──────────────────────────────────────────────────

def render_onboarding():
    st.markdown("### 🌸 Welcome to MamaCare!")
    st.markdown("Let's set you up. This takes 30 seconds.")

    with st.form("onboarding"):
        col1, col2 = st.columns(2)
        with col1:
            mom_name = st.text_input("Your name", placeholder="Dharini")
            baby_name = st.text_input("Baby's name", placeholder="Aari")
        with col2:
            baby_dob = st.date_input("Baby's birthday", value=date.today() - timedelta(days=30),
                                     max_value=date.today())
            support_contact = st.text_input("Support person (optional)", placeholder="Partner, mom, friend...")

        submitted = st.form_submit_button("💜 Let's Go, Mama!")
        if submitted and mom_name and baby_name:
            data = get_data()
            data["profile"] = {
                "mom_name": mom_name.strip(),
                "baby_name": baby_name.strip(),
                "baby_dob": baby_dob.isoformat(),
                "support_contact": support_contact.strip() if support_contact else "",
                "created": datetime.now().isoformat(),
            }
            persist()
            st.balloons()
            st.rerun()


# ── Sidebar Navigation ─────────────────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown("## 🤱 MamaCare")
        data = get_data()
        profile = data.get("profile")

        if profile:
            weeks = weeks_postpartum(profile["baby_dob"])
            st.markdown(f"**{profile['mom_name']}** & **{profile['baby_name']}**")
            st.markdown(f"📅 Week {weeks} postpartum")
            milestone = AFFIRMATIONS.get_milestone(weeks)
            if milestone:
                st.info(milestone)
            st.divider()

        page = st.radio("Navigate", [
            "🏠 Dashboard",
            "👶 Baby Sleep",
            "😴 Mom Sleep",
            "🍼 Feeding",
            "🍽️ Mom Meals & Water",
            "💜 Mood Check-in",
            "📈 Trends & Insights",
            "📋 PPD Screening",
            "🌸 Affirmation Wall",
        ], label_visibility="collapsed")

        st.divider()
        st.markdown(f"💜 _{AFFIRMATIONS.get_affirmation('self_care')}_")
        st.divider()
        st.caption("🏆 Create AI Agents Championship 2026")
        st.caption("Dubai Chamber of Digital Economy")

        return page


# ── Dashboard ───────────────────────────────────────────────────

def render_dashboard():
    data = get_data()
    today = today_str()
    entries = entries_for_date(data, today)

    # Today's metrics
    baby_sleep_hrs = sum(e.get("duration_min", 0) for e in entries["baby_sleep"]) / 60
    mom_sleep_hrs = sum(e.get("duration_min", 0) for e in entries["mom_sleep"]) / 60
    feed_count = len(entries["feeds"])
    meal_count = len([m for m in entries["meals"] if m.get("meal_type") != "water"])
    water_ml = sum(e.get("water_ml", 0) for e in entries["meals"])
    moods = entries["moods"]

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(f"""<div class="metric-card">
            <div class="number">{mom_sleep_hrs:.1f}h</div>
            <div class="label">😴 Your Sleep</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="metric-card">
            <div class="number">{baby_sleep_hrs:.1f}h</div>
            <div class="label">👶 Baby Sleep</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="metric-card">
            <div class="number">{feed_count}</div>
            <div class="label">🍼 Feeds</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""<div class="metric-card">
            <div class="number">{meal_count}</div>
            <div class="label">🍽️ Meals</div>
        </div>""", unsafe_allow_html=True)
    with col5:
        st.markdown(f"""<div class="metric-card">
            <div class="number">{water_ml:.0f}</div>
            <div class="label">💧 Water (ml)</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Alerts
    alerts = generate_alerts(mom_sleep_hrs, meal_count, water_ml, moods, feed_count)
    if alerts:
        for a in alerts:
            st.markdown(f'<div class="alert-box">⚠️ {a}</div>', unsafe_allow_html=True)

    # Insights
    insights = generate_insights(mom_sleep_hrs, baby_sleep_hrs, feed_count, meal_count, water_ml, moods, data)
    if insights:
        for ins in insights:
            st.markdown(f'<div class="insight-box">💡 {ins}</div>', unsafe_allow_html=True)

    # Today's timeline
    st.markdown("### 📋 Today's Log")
    all_events = []
    for e in entries["baby_sleep"]:
        all_events.append({"time": e.get("start_time", ""), "icon": "👶", "text": f"Baby sleep: {e.get('duration_min',0):.0f} min ({e.get('sleep_type','nap')})"})
    for e in entries["mom_sleep"]:
        all_events.append({"time": e.get("start_time", ""), "icon": "😴", "text": f"Mom sleep: {e.get('duration_min',0):.0f} min · Quality: {e.get('quality','—')}"})
    for e in entries["feeds"]:
        ft = e.get('feed_type','').replace('_',' ').title()
        dur = f"· {e['duration_min']:.0f} min" if e.get('duration_min') else ""
        amt = f"· {e['amount_ml']:.0f}ml" if e.get('amount_ml') else ""
        all_events.append({"time": e.get("time", ""), "icon": "🍼", "text": f"Feed: {ft} {dur} {amt}".strip()})
    for e in entries["meals"]:
        mt = e.get("meal_type", "")
        if mt == "water":
            all_events.append({"time": e.get("time", ""), "icon": "💧", "text": f"Water: {e.get('water_ml',0):.0f}ml"})
        else:
            all_events.append({"time": e.get("time", ""), "icon": "🍽️", "text": f"{mt.title()}: {e.get('description','')}"})
    for e in entries["moods"]:
        mood_emojis = {"great": "😊", "good": "🙂", "okay": "😐", "low": "😔", "struggling": "😢"}
        all_events.append({"time": e.get("time", ""), "icon": mood_emojis.get(e.get("mood",""), "💜"), "text": f"Mood: {e.get('mood','').title()} · Energy: {e.get('energy',3)}/5"})

    all_events.sort(key=lambda x: x.get("time", ""), reverse=True)

    if all_events:
        for ev in all_events:
            st.markdown(f"**{ev['time']}** {ev['icon']} {ev['text']}")
    else:
        st.info("No entries yet today. Start logging to see your timeline! 💜")


# ── Baby Sleep Page ─────────────────────────────────────────────

def render_baby_sleep():
    st.markdown("### 👶 Baby Sleep Tracker")
    data = get_data()
    profile = data.get("profile", {})
    baby = profile.get("baby_name", "Baby")

    render_affirmation()

    with st.form("baby_sleep_form", clear_on_submit=True):
        st.markdown(f"**Log {baby}'s sleep**")
        col1, col2 = st.columns(2)
        with col1:
            sleep_type = st.selectbox("Type", ["Nap", "Night Sleep"])
            start_time = st.time_input("Fell asleep at", value=datetime.now().replace(second=0))
        with col2:
            duration = st.number_input("Duration (minutes)", min_value=1, max_value=720, value=45, step=5)
            notes = st.text_input("Notes (optional)", placeholder="Fussy, needed rocking...")

        submitted = st.form_submit_button(f"💤 Log {baby}'s Sleep")
        if submitted:
            entry = {
                "date": today_str(),
                "start_time": start_time.strftime("%H:%M"),
                "duration_min": duration,
                "sleep_type": sleep_type.lower().replace(" ", "_"),
                "notes": notes,
                "logged_at": datetime.now().isoformat(),
            }
            data["baby_sleep"].append(entry)
            persist()
            st.success(f"✅ Logged! {baby} slept for {duration} min. {AFFIRMATIONS.get_affirmation('sleep')}")
            st.rerun()

    # Recent log
    today_entries = [e for e in data["baby_sleep"] if e.get("date") == today_str()]
    if today_entries:
        st.markdown(f"**Today's sleep log for {baby}:**")
        total = sum(e.get("duration_min", 0) for e in today_entries)
        for e in reversed(today_entries):
            st.markdown(f"- 💤 **{e['start_time']}** — {e['duration_min']} min ({e.get('sleep_type','nap')}) {e.get('notes','')}")
        st.metric("Total today", f"{total/60:.1f} hours")


# ── Mom Sleep Page ──────────────────────────────────────────────

def render_mom_sleep():
    st.markdown("### 😴 Your Sleep Tracker")
    st.markdown("*Tracking YOUR sleep is just as important as tracking baby's.*")
    data = get_data()

    render_affirmation()

    with st.form("mom_sleep_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            start_time = st.time_input("Fell asleep at", value=(datetime.now() - timedelta(hours=3)).replace(second=0))
            duration = st.number_input("Duration (minutes)", min_value=1, max_value=720, value=90, step=5)
        with col2:
            quality = st.select_slider("Sleep quality", ["Restless 😫", "Interrupted 😵‍💫", "Light 😐", "Deep 😴"],
                                       value="Light 😐")
            interruptions = st.number_input("Times woken up", min_value=0, max_value=20, value=1)

        notes = st.text_input("Notes", placeholder="Baby woke twice, couldn't fall back asleep...")
        submitted = st.form_submit_button("😴 Log My Sleep")
        if submitted:
            q_map = {"Restless 😫": "restless", "Interrupted 😵‍💫": "interrupted", "Light 😐": "light", "Deep 😴": "deep"}
            entry = {
                "date": today_str(),
                "start_time": start_time.strftime("%H:%M"),
                "duration_min": duration,
                "quality": q_map.get(quality, "light"),
                "interruptions": interruptions,
                "notes": notes,
                "logged_at": datetime.now().isoformat(),
            }
            data["mom_sleep"].append(entry)
            persist()
            hrs = duration / 60
            msg = AFFIRMATIONS.get_affirmation("sleep") if hrs < 5 else "🌟 Great rest!"
            st.success(f"✅ Logged {duration} min ({hrs:.1f}h). {msg}")
            st.rerun()

    today_entries = [e for e in data["mom_sleep"] if e.get("date") == today_str()]
    if today_entries:
        st.markdown("**Your sleep today:**")
        total = sum(e.get("duration_min", 0) for e in today_entries)
        for e in reversed(today_entries):
            st.markdown(f"- 😴 **{e['start_time']}** — {e['duration_min']} min · {e.get('quality','?')} · Woken {e.get('interruptions',0)}x")
        col1, col2 = st.columns(2)
        col1.metric("Total sleep", f"{total/60:.1f} hours")
        col2.metric("Total interruptions", sum(e.get("interruptions", 0) for e in today_entries))


# ── Feeding Page ────────────────────────────────────────────────

def render_feeding():
    st.markdown("### 🍼 Feeding Tracker")
    data = get_data()
    baby = data.get("profile", {}).get("baby_name", "Baby")

    render_affirmation()

    with st.form("feed_form", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            feed_type = st.selectbox("Type", ["Breast Left", "Breast Right", "Bottle Formula",
                                               "Bottle Expressed", "Solid Food"])
        with col2:
            feed_time = st.time_input("Time", value=datetime.now().replace(second=0))
            duration = st.number_input("Duration (min)", min_value=0, max_value=120, value=15, step=1)
        with col3:
            amount_ml = st.number_input("Amount (ml)", min_value=0, max_value=500, value=0, step=10,
                                        help="For bottles only")
            notes = st.text_input("Notes", placeholder="Latched well, fussy...")

        submitted = st.form_submit_button(f"🍼 Log Feed")
        if submitted:
            entry = {
                "date": today_str(),
                "time": feed_time.strftime("%H:%M"),
                "feed_type": feed_type.lower().replace(" ", "_"),
                "duration_min": duration if duration > 0 else None,
                "amount_ml": amount_ml if amount_ml > 0 else None,
                "notes": notes,
                "logged_at": datetime.now().isoformat(),
            }
            data["feeds"].append(entry)
            persist()
            count = len([e for e in data["feeds"] if e.get("date") == today_str()])
            st.success(f"✅ Feed #{count} logged! {AFFIRMATIONS.get_affirmation('feeding')}")
            st.rerun()

    today_feeds = [e for e in data["feeds"] if e.get("date") == today_str()]
    if today_feeds:
        st.markdown(f"**Today's feeds for {baby}: {len(today_feeds)} total**")
        for e in reversed(today_feeds):
            details = e.get("feed_type", "").replace("_", " ").title()
            if e.get("duration_min"):
                details += f" · {e['duration_min']} min"
            if e.get("amount_ml"):
                details += f" · {e['amount_ml']}ml"
            st.markdown(f"- 🍼 **{e['time']}** — {details} {e.get('notes','')}")

        target = "8-12 feeds" if weeks_postpartum(data.get("profile",{}).get("baby_dob","2026-01-01")) < 12 else "6-8 feeds"
        st.info(f"📊 Target: {target}/day for this age. Currently at {len(today_feeds)}.")


# ── Meals & Water Page ──────────────────────────────────────────

def render_meals():
    st.markdown("### 🍽️ Your Meals & Hydration")
    st.markdown("*You can't pour from an empty cup. Feed yourself too, mama.*")
    data = get_data()

    render_affirmation()

    tab1, tab2 = st.tabs(["🍽️ Log Meal", "💧 Log Water"])

    with tab1:
        with st.form("meal_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                meal_type = st.selectbox("Meal", ["Breakfast", "Lunch", "Dinner", "Snack"])
                meal_time = st.time_input("Time", value=datetime.now().replace(second=0), key="meal_time")
            with col2:
                description = st.text_input("What did you eat?", placeholder="Idli, chutney, coffee ☕")
            submitted = st.form_submit_button("🍽️ Log Meal")
            if submitted and description:
                entry = {
                    "date": today_str(),
                    "time": meal_time.strftime("%H:%M"),
                    "meal_type": meal_type.lower(),
                    "description": description,
                    "water_ml": 0,
                    "logged_at": datetime.now().isoformat(),
                }
                data["meals"].append(entry)
                persist()
                count = len([m for m in data["meals"] if m.get("date") == today_str() and m.get("meal_type") != "water"])
                st.success(f"✅ {meal_type} logged! That's {count} meal(s) today. {AFFIRMATIONS.get_affirmation('self_care')}")
                st.rerun()

    with tab2:
        with st.form("water_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                water_amount = st.selectbox("Amount", ["1 glass (250ml)", "2 glasses (500ml)",
                                                        "1 bottle (500ml)", "1 bottle (750ml)", "Custom"])
            with col2:
                custom_ml = st.number_input("Custom ml", min_value=50, max_value=2000, value=250, step=50)

            submitted = st.form_submit_button("💧 Log Water")
            if submitted:
                ml_map = {"1 glass (250ml)": 250, "2 glasses (500ml)": 500,
                          "1 bottle (500ml)": 500, "1 bottle (750ml)": 750, "Custom": custom_ml}
                ml = ml_map.get(water_amount, custom_ml)
                entry = {
                    "date": today_str(),
                    "time": datetime.now().strftime("%H:%M"),
                    "meal_type": "water",
                    "description": f"Water {ml}ml",
                    "water_ml": ml,
                    "logged_at": datetime.now().isoformat(),
                }
                data["meals"].append(entry)
                persist()
                total = sum(e.get("water_ml", 0) for e in data["meals"] if e.get("date") == today_str())
                st.success(f"💧 +{ml}ml! Total today: {total}ml")
                if total >= 2500:
                    st.balloons()
                    st.success("🌟 Amazing hydration! You're a water champion!")
                st.rerun()

    # Today's summary
    today_meals = [m for m in data["meals"] if m.get("date") == today_str()]
    meals_only = [m for m in today_meals if m.get("meal_type") != "water"]
    water_total = sum(m.get("water_ml", 0) for m in today_meals)

    col1, col2 = st.columns(2)
    with col1:
        st.metric("🍽️ Meals today", len(meals_only))
        for m in reversed(meals_only):
            st.markdown(f"- **{m['time']}** {m.get('meal_type','').title()}: {m.get('description','')}")
    with col2:
        progress = min(water_total / 2500, 1.0)
        st.metric("💧 Water today", f"{water_total}ml / 2500ml")
        st.progress(progress, text=f"{progress*100:.0f}% of daily goal")


# ── Mood Check-in Page ──────────────────────────────────────────

def render_mood():
    st.markdown("### 💜 How Are You Feeling, Mama?")
    st.markdown("*No judgment. No right answers. Just honesty.*")
    data = get_data()

    render_affirmation()

    with st.form("mood_form", clear_on_submit=True):
        mood = st.select_slider(
            "Overall mood",
            options=["Struggling 😢", "Low 😔", "Okay 😐", "Good 🙂", "Great 😊"],
            value="Okay 😐"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            energy = st.slider("⚡ Energy level", 1, 5, 3, help="1 = exhausted, 5 = energized")
        with col2:
            anxiety = st.slider("😰 Anxiety level", 1, 5, 1, help="1 = calm, 5 = very anxious")
        with col3:
            bonding = st.slider("🤱 Bonding feeling", 1, 5, 3, help="1 = disconnected, 5 = deeply bonded")

        notes = st.text_area("What's on your mind?", placeholder="I'm tired but baby smiled today and it made everything better...",
                             height=100)
        submitted = st.form_submit_button("💜 Log How I Feel")

        if submitted:
            mood_map = {"Struggling 😢": "struggling", "Low 😔": "low", "Okay 😐": "okay",
                        "Good 🙂": "good", "Great 😊": "great"}
            mood_val = mood_map.get(mood, "okay")
            entry = {
                "date": today_str(),
                "time": datetime.now().strftime("%H:%M"),
                "mood": mood_val,
                "energy": energy,
                "anxiety": anxiety,
                "bonding": bonding,
                "notes": notes,
                "logged_at": datetime.now().isoformat(),
            }
            data["moods"].append(entry)
            persist()

            # Context-specific response
            responses = {
                "great": "🌟 That's wonderful! Hold onto this feeling. You deserve joy!",
                "good": "🙂 Glad you're doing okay! You're handling this beautifully.",
                "okay": "😐 Just okay is perfectly fine. Not every day needs to be great.",
                "low": f"💜 I'm sorry you're feeling down. That's so valid. {AFFIRMATIONS.get_affirmation('emotional')}",
                "struggling": None,
            }

            if mood_val == "struggling":
                st.markdown(f"""<div class="crisis-box">
                    <h4>💜 Oh mama, I hear you. Struggling doesn't mean failing.</h4>
                    <p>Right now, all you need to do is:</p>
                    <ol>
                        <li><b>Breathe.</b> In for 4, hold for 4, out for 4.</li>
                        <li><b>Tell someone.</b> Text your partner, friend, or doctor.</li>
                        <li><b>Be gentle with yourself.</b> This is HARD.</li>
                    </ol>
                    <p>📞 <b>Postpartum Support International: 1-800-944-4773</b><br>
                    📱 Text HOME to 741741 for crisis support<br><br>
                    <b>You are not alone. 💜</b></p>
                </div>""", unsafe_allow_html=True)
            else:
                st.success(responses.get(mood_val, "Thank you for sharing. 💜"))

            if anxiety >= 4:
                st.warning("🫂 Anxiety is really common postpartum. If it feels like it's taking over, "
                          "talk to your doctor — there are safe, effective treatments even while breastfeeding.")
            st.rerun()

    # Recent moods
    today_moods = [m for m in data["moods"] if m.get("date") == today_str()]
    if today_moods:
        st.markdown("**Today's check-ins:**")
        for m in reversed(today_moods):
            mood_emojis = {"great": "😊", "good": "🙂", "okay": "😐", "low": "😔", "struggling": "😢"}
            em = mood_emojis.get(m.get("mood", ""), "💜")
            st.markdown(f"- **{m['time']}** {em} {m.get('mood','').title()} · "
                       f"Energy: {'⚡'*m.get('energy',3)} · "
                       f"Anxiety: {m.get('anxiety',1)}/5 · "
                       f"Bonding: {'❤️'*m.get('bonding',3)}")
            if m.get("notes"):
                st.caption(f"  _{m['notes']}_")


# ── Trends & Insights ──────────────────────────────────────────

def render_trends():
    st.markdown("### 📈 Your Trends & Patterns")
    st.markdown("*Data tells a story. Let's find the patterns that help you thrive.*")
    data = get_data()

    days = st.slider("Show last N days", 3, 30, 7)
    dates = [(date.today() - timedelta(days=i)).isoformat() for i in range(days)]
    dates.reverse()

    # ── Sleep Trend ────────────────────────────────────────────
    st.markdown("#### 😴 Sleep Trend")
    mom_sleep_data = []
    baby_sleep_data = []
    for d in dates:
        mom_hrs = sum(e.get("duration_min", 0) for e in data["mom_sleep"] if e.get("date") == d) / 60
        baby_hrs = sum(e.get("duration_min", 0) for e in data["baby_sleep"] if e.get("date") == d) / 60
        mom_sleep_data.append(mom_hrs)
        baby_sleep_data.append(baby_hrs)

    fig_sleep = go.Figure()
    fig_sleep.add_trace(go.Scatter(x=dates, y=mom_sleep_data, name="Your Sleep",
                                    line=dict(color="#9c27b0", width=3), mode="lines+markers",
                                    fill="tozeroy", fillcolor="rgba(156,39,176,0.1)"))
    fig_sleep.add_trace(go.Scatter(x=dates, y=baby_sleep_data, name="Baby Sleep",
                                    line=dict(color="#42a5f5", width=3), mode="lines+markers",
                                    fill="tozeroy", fillcolor="rgba(66,165,245,0.1)"))
    fig_sleep.add_hline(y=7, line_dash="dash", line_color="green", annotation_text="Recommended 7h+")
    fig_sleep.update_layout(height=350, margin=dict(l=20, r=20, t=30, b=20),
                            yaxis_title="Hours", xaxis_title="", legend=dict(orientation="h"))
    st.plotly_chart(fig_sleep, use_container_width=True)

    # ── Mood Trend ─────────────────────────────────────────────
    st.markdown("#### 💜 Mood Trend")
    mood_scores_map = {"great": 5, "good": 4, "okay": 3, "low": 2, "struggling": 1}
    mood_data = []
    energy_data = []
    anxiety_data = []
    for d in dates:
        day_moods = [m for m in data["moods"] if m.get("date") == d]
        if day_moods:
            avg_mood = sum(mood_scores_map.get(m.get("mood", "okay"), 3) for m in day_moods) / len(day_moods)
            avg_energy = sum(m.get("energy", 3) for m in day_moods) / len(day_moods)
            avg_anxiety = sum(m.get("anxiety", 1) for m in day_moods) / len(day_moods)
        else:
            avg_mood = None
            avg_energy = None
            avg_anxiety = None
        mood_data.append(avg_mood)
        energy_data.append(avg_energy)
        anxiety_data.append(avg_anxiety)

    fig_mood = go.Figure()
    fig_mood.add_trace(go.Scatter(x=dates, y=mood_data, name="Mood",
                                   line=dict(color="#e91e63", width=3), mode="lines+markers",
                                   connectgaps=True))
    fig_mood.add_trace(go.Scatter(x=dates, y=energy_data, name="Energy",
                                   line=dict(color="#ff9800", width=2, dash="dot"), mode="lines+markers",
                                   connectgaps=True))
    fig_mood.add_trace(go.Scatter(x=dates, y=anxiety_data, name="Anxiety",
                                   line=dict(color="#f44336", width=2, dash="dash"), mode="lines+markers",
                                   connectgaps=True))
    fig_mood.update_layout(height=350, margin=dict(l=20, r=20, t=30, b=20),
                           yaxis_title="Score (1-5)", yaxis=dict(range=[0, 5.5]),
                           legend=dict(orientation="h"))
    st.plotly_chart(fig_mood, use_container_width=True)

    # ── Feeding Consistency ────────────────────────────────────
    st.markdown("#### 🍼 Feeding Consistency")
    feed_counts = []
    for d in dates:
        count = len([e for e in data["feeds"] if e.get("date") == d])
        feed_counts.append(count)

    fig_feeds = go.Figure()
    colors = ["#66bb6a" if 8 <= c <= 12 else ("#ff9800" if c > 0 else "#e0e0e0") for c in feed_counts]
    fig_feeds.add_trace(go.Bar(x=dates, y=feed_counts, marker_color=colors, name="Feeds"))
    fig_feeds.add_hline(y=8, line_dash="dash", line_color="green", annotation_text="Min 8/day")
    fig_feeds.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=20), yaxis_title="Feeds")
    st.plotly_chart(fig_feeds, use_container_width=True)

    # ── Hydration ──────────────────────────────────────────────
    st.markdown("#### 💧 Hydration")
    water_data = []
    for d in dates:
        ml = sum(e.get("water_ml", 0) for e in data["meals"] if e.get("date") == d)
        water_data.append(ml)

    fig_water = go.Figure()
    w_colors = ["#42a5f5" if w >= 2000 else ("#ff9800" if w >= 1000 else "#ef5350") for w in water_data]
    fig_water.add_trace(go.Bar(x=dates, y=water_data, marker_color=w_colors, name="Water (ml)"))
    fig_water.add_hline(y=2500, line_dash="dash", line_color="blue", annotation_text="Goal: 2500ml")
    fig_water.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=20), yaxis_title="ml")
    st.plotly_chart(fig_water, use_container_width=True)

    # ── Nutrition ──────────────────────────────────────────────
    st.markdown("#### 🍽️ Meals Per Day")
    meal_counts = []
    for d in dates:
        count = len([m for m in data["meals"] if m.get("date") == d and m.get("meal_type") != "water"])
        meal_counts.append(count)

    fig_meals = go.Figure()
    m_colors = ["#66bb6a" if c >= 3 else ("#ff9800" if c >= 1 else "#ef5350") for c in meal_counts]
    fig_meals.add_trace(go.Bar(x=dates, y=meal_counts, marker_color=m_colors, name="Meals"))
    fig_meals.add_hline(y=3, line_dash="dash", line_color="green", annotation_text="Min 3/day")
    fig_meals.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=20), yaxis_title="Meals")
    st.plotly_chart(fig_meals, use_container_width=True)

    # ── Sleep vs Mood Correlation ──────────────────────────────
    st.markdown("#### 🧠 Sleep ↔ Mood Correlation")
    corr_sleep = []
    corr_mood = []
    for d in dates:
        s = sum(e.get("duration_min", 0) for e in data["mom_sleep"] if e.get("date") == d) / 60
        day_moods = [m for m in data["moods"] if m.get("date") == d]
        if day_moods and s > 0:
            m_avg = sum(mood_scores_map.get(m.get("mood", "okay"), 3) for m in day_moods) / len(day_moods)
            corr_sleep.append(s)
            corr_mood.append(m_avg)

    if len(corr_sleep) >= 3:
        fig_corr = go.Figure()
        fig_corr.add_trace(go.Scatter(x=corr_sleep, y=corr_mood, mode="markers+text",
                                       marker=dict(size=15, color="#9c27b0", opacity=0.7),
                                       text=["" for _ in corr_sleep]))
        fig_corr.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=20),
                               xaxis_title="Sleep (hours)", yaxis_title="Mood (1-5)",
                               yaxis=dict(range=[0, 5.5]))
        st.plotly_chart(fig_corr, use_container_width=True)
        st.info("📊 This chart shows how your sleep affects your mood. More dots in the top-right = winning! "
                "If you see a pattern of low sleep + low mood, that's your body asking for help.")
    else:
        st.info("Log sleep + mood for 3+ days to see the correlation between your sleep and mood! 📊")

    # ── Weekly summary insight ─────────────────────────────────
    st.markdown("---")
    st.markdown("#### 💡 AI Insights")
    insights = []
    if mom_sleep_data and max(mom_sleep_data) > 0:
        avg_sleep = sum(s for s in mom_sleep_data if s > 0) / max(len([s for s in mom_sleep_data if s > 0]), 1)
        if avg_sleep < 5:
            insights.append("⚠️ Your average sleep is under 5 hours. This is a risk factor for PPD. Please prioritize rest and ask for help.")
        elif avg_sleep < 7:
            insights.append(f"😴 Your average sleep is {avg_sleep:.1f}h. Try to squeeze in naps — even 20 min helps!")
        else:
            insights.append(f"🌟 Averaging {avg_sleep:.1f}h of sleep — wonderful for a new mom!")

    low_mood_days = sum(1 for m in mood_data if m is not None and m <= 2)
    if low_mood_days >= 3:
        insights.append("💜 Your mood has been low for 3+ days. Consider taking the EPDS screening and sharing results with your doctor.")
    elif low_mood_days >= 1:
        insights.append(f"💛 You had {low_mood_days} low mood day(s). That's normal, but keep tracking — patterns matter.")

    zero_feed_days = sum(1 for f in feed_counts if f == 0)
    if zero_feed_days > 0:
        insights.append(f"🍼 {zero_feed_days} day(s) with no feeds logged. Try to log consistently — it helps spot patterns!")

    for i in insights:
        st.markdown(f'<div class="insight-box">{i}</div>', unsafe_allow_html=True)

    if not insights:
        st.markdown(f'<div class="insight-box">Keep logging! More data = better insights. You\'re building a picture of your wellness. 💜</div>',
                    unsafe_allow_html=True)


# ── EPDS Screening ──────────────────────────────────────────────

def render_epds():
    st.markdown("### 📋 Edinburgh Postnatal Depression Scale")
    st.markdown("*A widely-used screening tool — NOT a diagnosis. Answer based on the **past 7 days**.*")
    st.info("💜 There are no wrong answers. This is for YOU. Your answers are stored only on your device.")

    data = get_data()

    questions = [
        ("I have been able to laugh and see the funny side of things",
         ["As much as I always could (0)", "Not quite so much now (1)", "Definitely not so much now (2)", "Not at all (3)"]),
        ("I have looked forward with enjoyment to things",
         ["As much as I ever did (0)", "Rather less than I used to (1)", "Definitely less than I used to (2)", "Hardly at all (3)"]),
        ("I have blamed myself unnecessarily when things went wrong",
         ["No, never (0)", "Not very often (1)", "Yes, some of the time (2)", "Yes, most of the time (3)"]),
        ("I have been anxious or worried for no good reason",
         ["No, not at all (0)", "Hardly ever (1)", "Yes, sometimes (2)", "Yes, very often (3)"]),
        ("I have felt scared or panicky for no very good reason",
         ["No, not at all (0)", "No, not much (1)", "Yes, sometimes (2)", "Yes, quite a lot (3)"]),
        ("Things have been getting on top of me",
         ["No, I have been coping (0)", "No, most of the time I cope (1)", "Yes, sometimes I can't cope (2)", "Yes, most of the time I can't cope (3)"]),
        ("I have been so unhappy that I have had difficulty sleeping",
         ["No, not at all (0)", "Not very often (1)", "Yes, sometimes (2)", "Yes, most of the time (3)"]),
        ("I have felt sad or miserable",
         ["No, not at all (0)", "Not very often (1)", "Yes, quite often (2)", "Yes, most of the time (3)"]),
        ("I have been so unhappy that I have been crying",
         ["No, never (0)", "Only occasionally (1)", "Yes, quite often (2)", "Yes, most of the time (3)"]),
        ("The thought of harming myself has occurred to me",
         ["Never (0)", "Hardly ever (1)", "Sometimes (2)", "Yes, quite often (3)"]),
    ]

    with st.form("epds_form"):
        answers = []
        for i, (q, opts) in enumerate(questions):
            st.markdown(f"**Q{i+1}.** {q}")
            choice = st.radio("Select", opts, key=f"epds_q{i}", label_visibility="collapsed")
            score = int(choice.split("(")[1].split(")")[0])
            answers.append(score)
            st.markdown("---")

        submitted = st.form_submit_button("📋 Submit Screening")
        if submitted:
            total = sum(answers)
            entry = {
                "date": today_str(),
                "time": datetime.now().strftime("%H:%M"),
                "answers": answers,
                "total_score": total,
                "logged_at": datetime.now().isoformat(),
            }
            data["epds"].append(entry)
            persist()

            if answers[9] > 0:  # self-harm question
                st.markdown(f"""<div class="crisis-box">
                    <h4>💜 I see you've had thoughts of self-harm.</h4>
                    <p>These thoughts are more common than people talk about, and they don't make you a bad person or mom.
                    But please, PLEASE reach out to someone right now.</p>
                    <p>🆘 <b>Postpartum Support International: 1-800-944-4773</b><br>
                    📱 Text HOME to 741741 (Crisis Text Line)<br>
                    🏥 Contact your doctor or midwife TODAY<br>
                    💛 Tell someone you trust how you're feeling</p>
                </div>""", unsafe_allow_html=True)

            if total <= 8:
                risk = "LOW"
                color = "green"
                msg = "That's reassuring! But remember, feelings fluctuate. Keep tracking."
                rec = "Retake every 2-4 weeks during the first year. Keep being kind to yourself. 🌸"
            elif total <= 12:
                risk = "MODERATE"
                color = "orange"
                msg = "Some depressive symptoms detected. This is in the 'keep an eye on it' range."
                rec = "Retake in 1-2 weeks. Mention how you're feeling at your next doctor visit. Lean on your support system. 💜"
            else:
                risk = "HIGH"
                color = "red"
                msg = "This suggests significant symptoms. This is NOT your fault. PPD is a medical condition, not a character flaw."
                rec = "📞 Please schedule a doctor appointment this week. Share this result with them. Treatment works. You WILL feel like yourself again. 💜"

            st.markdown(f"### Score: {total}/30 — Risk: :{color}[{risk}]")
            st.markdown(msg)
            st.info(f"📌 **Recommendation:** {rec}")
            st.warning("⚕️ This is a screening tool, NOT a diagnosis. Always share results with your healthcare provider.")

    # Past screenings
    if data["epds"]:
        st.markdown("---")
        st.markdown("#### 📈 Screening History")
        epds_dates = [e.get("date", "") for e in data["epds"]]
        epds_scores = [e.get("total_score", 0) for e in data["epds"]]

        fig = go.Figure()
        colors = ["green" if s <= 8 else ("orange" if s <= 12 else "red") for s in epds_scores]
        fig.add_trace(go.Scatter(x=epds_dates, y=epds_scores, mode="lines+markers",
                                  marker=dict(size=12, color=colors), line=dict(color="#9c27b0", width=2)))
        fig.add_hline(y=8, line_dash="dash", line_color="green", annotation_text="Low risk ≤8")
        fig.add_hline(y=12, line_dash="dash", line_color="orange", annotation_text="Moderate ≤12")
        fig.update_layout(height=300, yaxis_title="EPDS Score", yaxis=dict(range=[0, 30]))
        st.plotly_chart(fig, use_container_width=True)


# ── Affirmation Wall ────────────────────────────────────────────

def render_affirmation_wall():
    st.markdown("### 🌸 Affirmation Wall")
    st.markdown(f"*{AFFIRMATIONS.get_all_count()}+ affirmations, written for YOU.*")
    st.markdown("*Tap a category to get what you need right now.*")

    categories = {
        "💜 General Love": "general",
        "😴 Sleep Deprived": "sleep",
        "🍼 Feeding Struggles": "feeding",
        "💛 Emotional Support": "emotional",
        "🧘 Self-Care": "self_care",
        "🤝 Support System": "support",
        "💪 Body Recovery": "body",
        "🇮🇳 Desi Mom": "desi",
    }

    cols = st.columns(4)
    for i, (label, cat) in enumerate(categories.items()):
        with cols[i % 4]:
            if st.button(label, key=f"aff_{cat}", use_container_width=True):
                st.session_state.wall_category = cat

    cat = st.session_state.get("wall_category", "general")
    st.markdown("---")

    # Show 5 random affirmations from selected category
    affirmations = AFFIRMATIONS.get_random_mix(1)  # fallback
    from affirmations import (GENERAL, SLEEP_DEPRIVED, FEEDING, EMOTIONAL,
                              SELF_CARE, SUPPORT, BODY_RECOVERY, DESI_MOM)
    pools = {
        "general": GENERAL, "sleep": SLEEP_DEPRIVED, "feeding": FEEDING,
        "emotional": EMOTIONAL, "self_care": SELF_CARE, "support": SUPPORT,
        "body": BODY_RECOVERY, "desi": DESI_MOM,
    }
    pool = pools.get(cat, GENERAL)
    sample = random.sample(pool, min(5, len(pool)))

    for a in sample:
        st.markdown(f"""<div class="affirmation-card">{a}</div>""", unsafe_allow_html=True)

    if st.button("🔄 Show More", key="more_affirm"):
        st.rerun()

    # Time-based affirmation
    st.markdown("---")
    st.markdown("#### 🕐 Just For Right Now")
    st.markdown(f"""<div class="affirmation-card" style="background: linear-gradient(135deg, #e1bee7, #b2dfdb);">
        {AFFIRMATIONS.get_time_based()}
    </div>""", unsafe_allow_html=True)

    # Milestone
    data = get_data()
    profile = data.get("profile")
    if profile:
        weeks = weeks_postpartum(profile["baby_dob"])
        milestone = AFFIRMATIONS.get_milestone(weeks)
        st.markdown(f"""<div class="affirmation-card" style="background: linear-gradient(135deg, #fff9c4, #ffe0b2);">
            {milestone}
        </div>""", unsafe_allow_html=True)


# ── Insight Generator ───────────────────────────────────────────

def generate_alerts(mom_sleep, meal_count, water_ml, moods, feed_count):
    alerts = []
    hour = datetime.now().hour
    if 0 < mom_sleep < 3:
        alerts.append("CRITICAL: Less than 3 hours of sleep. Please ask someone for help today.")
    struggling = [m for m in moods if m.get("mood") == "struggling"]
    if len(struggling) >= 2:
        alerts.append("You've been struggling today. Please reach out: Postpartum Support Intl 1-800-944-4773")
    high_anx = [m for m in moods if m.get("anxiety", 1) >= 4]
    if high_anx and mom_sleep < 4:
        alerts.append("High anxiety + low sleep. Please talk to your doctor if this persists.")
    if hour >= 14 and meal_count == 0:
        alerts.append("It's afternoon and no meals logged. Please eat something, mama.")
    if hour >= 16 and water_ml < 250:
        alerts.append("Very low water intake. Dehydration worsens fatigue and can reduce milk supply.")
    return alerts


def generate_insights(mom_sleep, baby_sleep, feeds, meals, water, moods, data):
    insights = []
    profile = data.get("profile")

    if mom_sleep > 0:
        if mom_sleep < 4:
            insights.append(f"You got {mom_sleep:.1f}h of sleep. Can you nap when baby sleeps?")
        elif mom_sleep >= 7:
            insights.append(f"🌟 {mom_sleep:.1f}h of sleep — wonderful for recovery!")

    if feeds > 0:
        insights.append(f"{feeds} feeds today. {'Right on track!' if 8 <= feeds <= 12 else 'Newborns need 8-12/day.'}")

    if meals >= 3:
        insights.append(f"🌟 {meals} meals — you're nourishing yourself well!")
    elif meals == 0:
        insights.append(AFFIRMATIONS.get_affirmation("self_care"))

    if water >= 2000:
        insights.append("💧 Great hydration today!")
    elif water < 500:
        insights.append("💧 Drink more water — it helps with energy and milk supply!")

    if profile:
        weeks = weeks_postpartum(profile["baby_dob"])
        if weeks <= 2:
            insights.append(f"Week {weeks}: Your body is still healing. Rest is literally medicine.")
        elif weeks <= 6:
            insights.append(f"Week {weeks}: The 'fourth trimester' is real. Give yourself grace.")
        elif weeks <= 12:
            insights.append(f"Week {weeks}: You're in the thick of it. It DOES get easier. 💜")

    return insights


# ── Main App ────────────────────────────────────────────────────

def main():
    render_header()
    data = get_data()

    if not data.get("profile"):
        render_onboarding()
        return

    page = render_sidebar()

    if page == "🏠 Dashboard":
        render_dashboard()
    elif page == "👶 Baby Sleep":
        render_baby_sleep()
    elif page == "😴 Mom Sleep":
        render_mom_sleep()
    elif page == "🍼 Feeding":
        render_feeding()
    elif page == "🍽️ Mom Meals & Water":
        render_meals()
    elif page == "💜 Mood Check-in":
        render_mood()
    elif page == "📈 Trends & Insights":
        render_trends()
    elif page == "📋 PPD Screening":
        render_epds()
    elif page == "🌸 Affirmation Wall":
        render_affirmation_wall()


if __name__ == "__main__":
    main()
