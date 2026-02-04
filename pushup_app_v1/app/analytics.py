# app/analytics.py — sqlite logging, simple queries
import sqlite3
import time
import os
from datetime import datetime, date

DB_PATH = os.path.join(os.path.dirname(__file__), "workouts.db")

def _conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn

def init_db():
    conn = _conn()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS workouts (
                    id INTEGER PRIMARY KEY,
                    timestamp REAL,
                    exercise TEXT,
                    reps INTEGER,
                    duration REAL
                 )""")
    conn.commit()
    conn.close()

def log_workout(exercise, reps, duration_seconds):
    conn = _conn()
    c = conn.cursor()
    c.execute("INSERT INTO workouts (timestamp, exercise, reps, duration) VALUES (?, ?, ?, ?)",
              (time.time(), exercise, reps, duration_seconds))
    conn.commit()
    conn.close()

def summary_last_n(n=10):
    conn = _conn()
    c = conn.cursor()
    c.execute("SELECT timestamp, exercise, reps, duration FROM workouts ORDER BY timestamp DESC LIMIT ?", (n,))
    rows = c.fetchall()
    conn.close()
    out = []
    for ts, ex, reps, dur in rows:
        out.append({"time": datetime.fromtimestamp(ts).isoformat(), "exercise": ex, "reps": reps, "duration": dur})
    return out

def daily_totals():
    conn = _conn()
    c = conn.cursor()
    c.execute("SELECT date(datetime(timestamp, 'unixepoch')), sum(reps) FROM workouts GROUP BY date(datetime(timestamp, 'unixepoch')) ORDER BY date(datetime(timestamp, 'unixepoch'))")
    rows = c.fetchall()
    conn.close()
    return rows

def current_streak():
    # count consecutive days with >0 reps ending today
    rows = daily_totals()
    days = [r[0] for r in rows]
    if not days:
        return 0
    from datetime import datetime, timedelta
    streak = 0
    today = datetime.now().date()
    for i in range(len(days)-1, -1, -1):
        d = datetime.strptime(days[i], "%Y-%m-%d").date()
        if (today - d).days == streak:
            streak += 1
            continue
        else:
            break
    return streak
