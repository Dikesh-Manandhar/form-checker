# app/tts.py — lightweight async TTS wrapper
import pyttsx3, threading

_engine = None

def _init_engine():
    global _engine
    if _engine is None:
        _engine = pyttsx3.init()
        # optional voice properties
        _engine.setProperty('rate', 160)
    return _engine

def speak_async(text):
    def _speak():
        eng = _init_engine()
        eng.say(text)
        eng.runAndWait()
    t = threading.Thread(target=_speak, daemon=True)
    t.start()
