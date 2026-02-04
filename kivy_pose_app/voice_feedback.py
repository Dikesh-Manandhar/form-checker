"""voice_feedback.py - conversational cues + TTS helper"""

import random
import time
import threading

try:
    import pyttsx3
    _TTS_AVAILABLE = True
except Exception:  # pragma: no cover - fallback when engine missing
    _TTS_AVAILABLE = False

_engine = None
_TTS_COOLDOWN = 2.5
_last_tts = 0.0


def _ensure_engine(rate=165, volume=1.0):
    global _engine
    if not _TTS_AVAILABLE:
        return None
    if _engine is None:
        _engine = pyttsx3.init()
        _engine.setProperty("rate", rate)
        _engine.setProperty("volume", volume)
    return _engine


def speak(text, async_mode=True):
    if not _TTS_AVAILABLE:
        print("[TTS disabled]", text)
        return
    engine = _ensure_engine()
    def runner():
        engine.say(text)
        engine.runAndWait()
    if async_mode:
        threading.Thread(target=runner, daemon=True).start()
    else:
        runner()


POSITIVE_OPENERS = ["Nice!", "Great!", "Good job!", "Solid rep!", "Looking strong!"]
POSITIVE_CLOSERS = ["Keep it going.", "Nice and steady.", "Stay focused.", "Breathe and repeat."]
CORRECTIVE_OPENERS = ["Heads up:", "Try this:", "Quick fix:", "Note:"]
MOTIVATIONAL = ["You've got this.", "Take a breath and go again.", "Stay smooth and controlled."]


def make_feedback(exercise, quality, issues, trend_declining=False):
    if quality >= 0.85 and not issues:
        opener = random.choice(POSITIVE_OPENERS)
        mid = {
            "Pushups": "Back is flat and smooth reps.",
            "Squats": "Depth looks strong, keep chest up.",
            "Pullups": "Great control on each pull."
        }.get(exercise, "Nice work — keep steady.")
        closer = random.choice(POSITIVE_CLOSERS)
        return f"{opener} {mid} {closer}"
    if issues:
        phrases = {
            "back_misaligned": "Keep your back straight.",
            "head_misaligned": "Keep your head neutral.",
            "elbows_flare": "Tuck those elbows tighter.",
            "torso_tilt": "Avoid sagging or piking.",
            "knees_forward": "Don't let knees go past toes.",
            "insufficient_depth": "Sit a bit deeper.",
            "lean_forward": "Chest up, stay tall.",
            "no_full_extension": "Lock out at the bottom.",
            "swinging": "Slow down and control the swing."
        }
        priority = ["swinging", "torso_tilt", "back_misaligned", "knees_forward", "insufficient_depth", "elbows_flare", "no_full_extension", "head_misaligned", "lean_forward"]
        chosen = next((p for p in priority if p in issues), issues[0])
        opener = random.choice(CORRECTIVE_OPENERS)
        correction = phrases.get(chosen, "Adjust your form slightly.")
        if quality < 0.4 or trend_declining:
            closer = "Slow the tempo and reset position."
        else:
            closer = random.choice(MOTIVATIONAL)
        return f"{opener} {correction} {closer}"
    return "Keep moving with a steady rhythm."


def maybe_speak_once(text, force=False):
    global _last_tts
    now = time.time()
    if force or (now - _last_tts) > _TTS_COOLDOWN:
        speak(text)
        _last_tts = now
