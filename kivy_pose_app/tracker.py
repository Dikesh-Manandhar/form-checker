"""tracker.py - lightweight JSON logger for on-device stats"""

import json
import os
import time
from datetime import date, timedelta

DATA_FILE = os.path.join(os.path.dirname(__file__), "workouts.json")


def _ensure_file():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as fh:
            json.dump([], fh)


def log_session(exercise, reps, duration_seconds, calories):
    _ensure_file()
    record = {
        "exercise": exercise,
        "reps": int(reps),
        "duration_seconds": float(duration_seconds),
        "calories": float(calories),
        "timestamp": time.time(),
    }
    with open(DATA_FILE, "r+", encoding="utf-8") as fh:
        try:
            data = json.load(fh)
        except Exception:
            data = []
        data.append(record)
        fh.seek(0)
        json.dump(data, fh, indent=2)
    return record


def estimate_calories(exercise, reps, duration_seconds, weight_kg=70):
    per_rep = 0.5 if exercise.lower().startswith("push") else 0.35 if exercise.lower().startswith("squat") else 1.0
    base = per_rep * reps
    minutes = max(0.01, duration_seconds / 60.0)
    base += 3.0 * minutes
    base *= (weight_kg / 70.0)
    return float(base)


def current_streak():
    _ensure_file()
    with open(DATA_FILE, "r", encoding="utf-8") as fh:
        try:
            sessions = json.load(fh)
        except Exception:
            sessions = []
    days = set()
    for rec in sessions:
        if rec.get("reps", 0) > 0:
            days.add(date.fromtimestamp(rec.get("timestamp", 0)))
    streak = 0
    today = date.today()
    while today in days:
        streak += 1
        today -= timedelta(days=1)
    return streak
