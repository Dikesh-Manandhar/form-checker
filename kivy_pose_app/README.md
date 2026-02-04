# Kivy Pose Coach

Cross-platform (Android-ready) workout coach built with Kivy, Mediapipe, and OpenCV. It streams the camera feed, detects pose landmarks, counts pushups/squats/pullups, speaks coaching cues, and logs streaks locally.

## Features
- Live camera preview using OpenCV textures in Kivy.
- Pose smoothing + torso/arm-relative form checks.
- Finite-state machine counters for pushups, squats, pullups.
- Conversational voice feedback (pyttsx3 fallback to console).
- JSON workout log with calories + streak tracker.
- Buildozer spec for Android APK generation.

## Local Desktop Preview
```powershell
cd "c:\Users\User\OneDrive\Desktop\Pushup counter\kivy_pose_app"
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Android Build (WSL / Ubuntu)
1. Install dependencies (per instructions):
   ```bash
   sudo apt update && sudo apt upgrade -y
   sudo apt install git zip unzip python3-pip build-essential libssl-dev libffi-dev python3-dev zlib1g-dev
   pip install --user buildozer
   ```
2. From the project folder:
   ```bash
   buildozer init        # already pre-populated but safe to regenerate
   buildozer -v android debug
   ```
   APK appears under `bin/`.
3. Release build:
   ```bash
   buildozer android release
   jarsigner -verbose -sigalg SHA256withRSA -digestalg SHA-256 \
     -keystore mykey.keystore bin/*-release.apk alias_name
   ```

## Files
```
app.py              # Kivy application / controller
pose_utils.py       # landmark smoothing + geometry helpers
exercise_logic.py   # rep counters + normalized checks
voice_feedback.py   # conversational cues + TTS
tracker.py          # local workout log + streak
main.kv             # UI layout
assets/             # placeholder for icons/audio
buildozer.spec      # Android packaging config
requirements.txt    # desktop preview deps
```

## Notes
- Mediapipe + OpenCV add size to APK; consider MoveNet TF Lite for lighter builds when ready.
- pyttsx3 may not ship with Android speech voices; integrate platform-native TTS for production.
- Ensure camera + microphone permissions enabled on the device after installation.
