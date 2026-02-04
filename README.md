# Fitness Pose Coach 🏋️

AI-powered workout coach using computer vision to count reps, analyze form, and provide real-time feedback for pushups, squats, and pull-ups.

## � Getting Started

**👉 Use `pushup_app_v1/` - This is the main production version!**

See the Quick Start section below to get running immediately.

---

## 📁 Project Structure

This repository contains **two different implementations** of the fitness pose coach:

### 1. **pushup_app_v1/** - Main Production Version ⭐

**👈 START HERE** - This is the recommended version for all use cases.

Feature-rich desktop application with SQLite logging and comprehensive analytics.

**Features:**

- Tkinter GUI with exercise selector (Pushups/Squats/Pullups)
- Live webcam feed with skeleton overlay
- Rep counting with real-time form correction
- Text-to-speech feedback
- SQLite database for workout history
- Basic analytics and summary dashboard

**Quick Start:**

```powershell
cd pushup_app_v1
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

### 2. **kivy_pose_app/** - Cross-Platform Mobile Version

**Best for:** Android deployment and cross-platform mobile apps

Kivy-based application designed for Android with full cross-platform support.

**Features:**

- Live camera preview with Kivy UI framework
- Same pose detection and form analysis as desktop version
- Buildozer configuration for Android APK generation
- Touch-optimized UI with exercise selection
- Local workout logging on mobile devices

**Desktop Preview:**

```powershell
cd kivy_pose_app
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

**Android Build:**

```bash
# Install buildozer (Linux/WSL required)
pip install buildozer
cd kivy_pose_app
buildozer -v android debug
# APK will be in bin/ folder
```

---

### 3. **pushup_app_v1/** - Polished GUI Version

**Best for:** Production desktop app with advanced UI

Feature-rich desktop application with SQLite logging and comprehensive analytics.

**Features:**

- Tkinter GUI with exercise selector (Pushups/Squats/Pullups)
- Live webcam feed with skeleton overlay
- Rep counting with real-time form correction
- Text-to-speech feedback
- SQLite database for workout history
- Basic analytics and summary dashboard

**Quick Start:**

```powershell
cd pushup_app_v1
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

## 🎯 Which Version Should I Use?

| Use Case                  | Recommended Version |
| ------------------------- | ------------------- |
| Desktop app (recommended) | `pushup_app_v1` ⭐  |
| Android mobile app        | `kivy_pose_app`     |

---

## 🔧 Core Technology Stack

Both versions use:

- **MediaPipe** - Pose landmark detection
- **OpenCV** - Video capture and processing
- **NumPy** - Mathematical computations
- **pyttsx3** - Text-to-speech feedback

Platform-specific:

- **Tkinter** - Desktop UI (pushup_app_v1)
- **SQLite** - Data persistence (pushup_app_v1)
- **Kivy** - Mobile UI (kivy_pose_app)
- **Buildozer** - Android packaging (kivy_pose_app)

---

## 🚀 Common Setup Requirements

### Python Version

Both apps require **Python 3.8+**

### Camera Access

Ensure your webcam/camera is accessible and not being used by another application.

### Windows Voice (TTS)

For Windows users, if `pyttsx3` fails to initialize, the app will print feedback to console instead of speaking.

---

---

## 📊 Shared Features

✅ **Real-time pose detection** with 33 body landmarks  
✅ **Exercise support:** Pushups, Squats, Pull-ups  
✅ **Form analysis** using normalized body metrics  
✅ **Rep counting** with state machines  
✅ **Voice/text feedback** for coaching cues  
✅ **Workout logging** with streak tracking  
✅ **Quality trend detection** (suggests slowing down when form degrades)

---

## 📝 Development Notes

### Code Organization

Both versions follow similar architecture:

- `pose_utils.py` - Pose detection and landmark smoothing
- `exercise_logic.py` - Rep counters and form validation
- `voice_feedback.py` - Coaching cues and TTS
- `tracker.py` - Workout logging

### Form Checks

Both versions use **torso-normalized** measurements to handle different camera distances and body sizes:

- Hip angle for squat depth
- Elbow angle for pushup range
- Back straightness checks
- Arm alignment validation

---

## 🐛 Troubleshooting

**Camera not detected:**

- Check if another app is using the camera
- Try changing camera index in code (`cv2.VideoCapture(0)` → `cv2.VideoCapture(1)`)

**TTS not working:**

- Install Windows voice packs (Settings → Time & Language → Speech)
- App will fall back to console output

**Android build fails:**

- Use Linux or WSL for buildozer
- Ensure all dependencies are installed (see kivy_pose_app/README.md)

**MediaPipe errors:**

- Ensure good lighting for pose detection
- Stand within camera frame showing full body

---

## 📦 Repository Maintenance

### Ignored Files

The following are excluded from version control (see `.gitignore`):

- `__pycache__/` - Python bytecode
- `.venv/` - Virtual environments
- `*.pyc`, `*.pyo` - Compiled Python files
- `.DS_Store` - macOS metadata
- `*.db`, `*.sqlite` - Local databases
- `workouts.json` - Personal workout logs
- `bin/` - Build artifacts (Android APKs)

### Legacy Code

Older prototypes are archived in `/legacy` folder for reference.

---

## 🤝 Contributing

When contributing, please:

1. Work on `pushup_app_v1` for desktop features
2. Test on target platform (desktop/mobile)
3. Update the version-specific README if adding features
4. Follow existing code organization patterns

---

## 📄 License

This project is for educational and personal use. Please review individual dependencies' licenses.

---

## 🎓 Team Getting Started

1. **Clone the repository**

   ```bash
   git clone <your-repo-url>
   cd "Pushup counter"
   ```

2. **Set up pushup_app_v1 (recommended)**

   ```powershell
   cd pushup_app_v1
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Run the app**

   ```powershell
   python main.py
   ```

4. **For mobile development** - see kivy_pose_app/README.md

---

**Questions?** Check the README.md in each project folder for detailed setup instructions and feature documentation.
