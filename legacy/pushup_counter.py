import cv2
import tkinter as tk
from tkinter import ttk
import mediapipe as mp
import math
import numpy as np
import threading
import time
import pyttsx3

# Initialize TTS engine
engine = pyttsx3.init()

def speak_async(text):
    def speak():
        engine.say(text)
        engine.runAndWait()
    thread = threading.Thread(target=speak)
    thread.daemon = True
    thread.start()

# ---------------------------
# Pose Detector Class
# ---------------------------
class poseDetector():

    def __init__(self, mode=False, smooth=True, detectionCon=0.7, trackingCon=0.7):
        self.mpPose = mp.solutions.pose
        self.pose = self.mpPose.Pose(static_image_mode=mode,
                                     smooth_landmarks=smooth,
                                     min_detection_confidence=detectionCon,
                                     min_tracking_confidence=trackingCon)
        self.mpDraw = mp.solutions.drawing_utils

    def findPose(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.pose.process(imgRGB)
        if draw and self.results.pose_landmarks:
            self.mpDraw.draw_landmarks(img, self.results.pose_landmarks, self.mpPose.POSE_CONNECTIONS)
        return img
    
    def findPosition(self, img, draw=True):
        self.lmList = []
        if self.results.pose_landmarks:
            for id, lm in enumerate(self.results.pose_landmarks.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                self.lmList.append([id, cx, cy])
                if draw: 
                    cv2.circle(img, (cx, cy), 5, (0, 255, 0), cv2.FILLED)
        return self.lmList
    
    def findAngle(self, img, p1, p2, p3, draw=True):
        x1, y1 = self.lmList[p1][1:]
        x2, y2 = self.lmList[p2][1:]
        x3, y3 = self.lmList[p3][1:]

        angle = math.degrees(
            math.atan2(y3 - y2, x3 - x2) -
            math.atan2(y1 - y2, x1 - x2)
        )

        if angle < 0: angle += 360
        if angle > 180: angle = 360 - angle

        if draw:
            cv2.circle(img, (x1, y1), 10, (64, 127, 255), cv2.FILLED)
            cv2.circle(img, (x2, y2), 10, (64, 127, 255), cv2.FILLED)
            cv2.circle(img, (x3, y3), 10, (64, 127, 255), cv2.FILLED)
            cv2.circle(img, (x1, y1), 15, (64, 127, 255))
            cv2.circle(img, (x2, y2), 15, (64, 127, 255))
            cv2.circle(img, (x3, y3), 15, (64, 127, 255))
            cv2.line(img, (x1, y1), (x2, y2), (255, 127, 64), 3)
            cv2.line(img, (x2, y2), (x3, y3), (255, 127, 64), 3)

        return angle


# ---------------------------
# Form Correction Functions
# ---------------------------

def get_angle(lmList, p1, p2, p3):
    """Helper function to calculate angle between three points"""
    x1, y1 = lmList[p1][1], lmList[p1][2]
    x2, y2 = lmList[p2][1], lmList[p2][2]
    x3, y3 = lmList[p3][1], lmList[p3][2]
    angle = math.degrees(math.atan2(y3 - y2, x3 - x2) - math.atan2(y1 - y2, x1 - x2))
    if angle > 180: angle = 360 - angle
    elif angle < 0: angle = -angle
    return angle

def check_pushup_form(lmList):
    """Check push-up form and return feedback messages"""
    feedback = []
    if len(lmList) < 33:
        return feedback

    # Back straight: shoulders and hips roughly aligned horizontally
    shoulder_y = (lmList[11][2] + lmList[12][2]) / 2
    hip_y = (lmList[23][2] + lmList[24][2]) / 2
    if abs(shoulder_y - hip_y) > 80:
        feedback.append("Keep your back straight!")

    # Elbows inward: check angle at elbow
    left_elbow_angle = get_angle(lmList, 11, 13, 15)
    right_elbow_angle = get_angle(lmList, 12, 14, 16)
    if left_elbow_angle < 70 or right_elbow_angle < 70:
        feedback.append("Tuck your elbows in!")

    # Head neutral: avoid looking up/down too much
    nose_y = lmList[0][2]
    if nose_y < shoulder_y - 50:
        feedback.append("Keep your head neutral!")

    return feedback

def check_squat_form(lmList):
    """Check squat form and return feedback messages"""
    feedback = []
    if len(lmList) < 33:
        return feedback

    # Knees over toes: knee shouldn't go too far forward
    left_knee_x = lmList[26][1]
    left_ankle_x = lmList[28][1]
    right_knee_x = lmList[25][1]
    right_ankle_x = lmList[27][1]
    
    if left_knee_x > left_ankle_x + 50 or right_knee_x < right_ankle_x - 50:
        feedback.append("Keep knees over toes!")

    # Back straight: check spine alignment
    shoulder_y = (lmList[11][2] + lmList[12][2]) / 2
    hip_y = (lmList[23][2] + lmList[24][2]) / 2
    shoulder_x = (lmList[11][1] + lmList[12][1]) / 2
    hip_x = (lmList[23][1] + lmList[24][1]) / 2
    
    back_angle = abs(shoulder_x - hip_x)
    if back_angle > 100:
        feedback.append("Keep your back straight!")

    # Depth check: hips below knees
    knee_y = (lmList[25][2] + lmList[26][2]) / 2
    if hip_y < knee_y - 20:
        feedback.append("Go deeper!")

    return feedback

def check_pullup_form(lmList):
    """Check pull-up form and return feedback messages"""
    feedback = []
    if len(lmList) < 33:
        return feedback

    # Elbows fully extended at bottom
    left_elbow_angle = get_angle(lmList, 11, 13, 15)
    right_elbow_angle = get_angle(lmList, 12, 14, 16)
    
    shoulder_y = (lmList[11][2] + lmList[12][2]) / 2
    hip_y = (lmList[23][2] + lmList[24][2]) / 2
    
    # Check if at bottom position and elbows not extended
    if shoulder_y > hip_y - 50:
        if left_elbow_angle < 160 or right_elbow_angle < 160:
            feedback.append("Fully extend your arms!")

    # No swinging: check hip alignment
    left_hip_x = lmList[23][1]
    right_hip_x = lmList[24][1]
    left_shoulder_x = lmList[11][1]
    right_shoulder_x = lmList[12][1]
    
    hip_center = (left_hip_x + right_hip_x) / 2
    shoulder_center = (left_shoulder_x + right_shoulder_x) / 2
    
    if abs(hip_center - shoulder_center) > 80:
        feedback.append("Stop swinging!")

    return feedback


# ---------------------------
# Exercise Logic Classes
# ---------------------------

class PushupCounter:
    def __init__(self):
        self.count = 0
        self.dir = 0
    
    def update(self, angle):
        per = np.interp(angle, (40, 160), (100, 0))

        if per >= 95:
            if self.dir == 0:
                self.count += 0.5
                self.dir = 1
        
        if per <= 5:
            if self.dir == 1:
                self.count += 0.5
                self.dir = 0
        
        return int(per), int(self.count)


class SquatCounter:
    def __init__(self):
        self.count = 0
        self.dir = 0
    
    def update(self, angle):
        per = np.interp(angle, (60, 170), (100, 0))

        if per >= 95:
            if self.dir == 0:
                self.count += 0.5
                self.dir = 1
        
        if per <= 5:
            if self.dir == 1:
                self.count += 0.5
                self.dir = 0
        
        return int(per), int(self.count)


class PullupCounter:
    def __init__(self):
        self.count = 0
        self.dir = 0
        self.top_y = None   # highest (closest to bar)
        self.bottom_y = None  # lowest (arms extended)
        self.prev_display_per = None
        self.min_span = 60  # pixels
        self.locked = False
    
    def update(self, y):
        # Calibrate range dynamically until locked
        if not self.locked:
            if self.top_y is None or y < self.top_y:
                self.top_y = y
            if self.bottom_y is None or y > self.bottom_y:
                self.bottom_y = y
            if self.top_y is not None and self.bottom_y is not None:
                if (self.bottom_y - self.top_y) >= (self.min_span * 1.2):
                    self.locked = True

        # Maintain a minimum difference between top/bottom to avoid division by zero
        top = self.top_y
        bottom = self.bottom_y
        if top is None or bottom is None:
            return 0.0, int(self.count)
        if bottom - top < self.min_span:
            top = bottom - self.min_span

        per_raw = np.interp(y, [top, bottom], [100, 0])  # up => 100, down => 0
        per_raw = np.clip(per_raw, 0, 100)

        # Smooth percentage for UI only
        if self.prev_display_per is None:
            display_per = per_raw
        else:
            display_per = 0.5 * self.prev_display_per + 0.5 * per_raw
        self.prev_display_per = display_per

        # Use raw percentage for rep state transitions
        if per_raw >= 90:
            if self.dir == 0:
                self.count += 0.5
                self.dir = 1

        if per_raw <= 10:
            if self.dir == 1:
                self.count += 0.5
                self.dir = 0

        return float(display_per), int(self.count)

    def reset(self):
        self.top_y = None
        self.bottom_y = None
        self.prev_display_per = None
        self.locked = False
        self.dir = 0


# ---------------------------
# Workout Window
# ---------------------------
def start_workout(exercise_name):

    detector = poseDetector()
    cap = cv2.VideoCapture(0)

    if exercise_name == "Pushups":
        counter = PushupCounter()
    elif exercise_name == "Squats":
        counter = SquatCounter()
    elif exercise_name == "Pullups":
        counter = PullupCounter()

    count = 0
    pTime = 0
    last_feedback_time = 0
    
    while True:

        success, img = cap.read()
        img = cv2.resize(img, (1366, 780))

        img = detector.findPose(img, draw=True)
        lmList = detector.findPosition(img, draw=False)

        if len(lmList) != 0:

            if exercise_name == "Pushups":
                angle = detector.findAngle(img, 11, 13, 15)
                detector.findAngle(img, 12, 14, 16)
                per, count = counter.update(angle)

            elif exercise_name == "Squats":
                angle = detector.findAngle(img, 24, 26, 28)
                per, count = counter.update(angle)

            elif exercise_name == "Pullups":
                y = lmList[11][2]
                per, count = counter.update(y)

            # Form correction check
            if exercise_name == "Pushups":
                feedback_msgs = check_pushup_form(lmList)
            elif exercise_name == "Squats":
                feedback_msgs = check_squat_form(lmList)
            elif exercise_name == "Pullups":
                feedback_msgs = check_pullup_form(lmList)
            else:
                feedback_msgs = []

            img = cv2.flip(img, 1)
            
            # Progress bar percentage with color
            per_value = float(per)
            if (per_value >= 95 or per_value <= 5):
                color = (0, 255, 0)
            else:
                color = (0, 0, 255)
            cv2.putText(img, f'{per_value:5.1f}%', (1200, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)

            # Progress bar border + fill
            cv2.rectangle(img, (1200, 100), (1275, 650), (255, 255, 255), 2)
            bar = np.interp(per_value, (0, 100), (650, 100))
            cv2.rectangle(img, (1200, int(bar)), (1275, 650), color, cv2.FILLED)

            # Show count and exercise labels
            cv2.putText(img, str(int(count)), (50, 150), cv2.FONT_HERSHEY_SIMPLEX,
                        4, (255, 255, 255), 10)
            cv2.putText(img, exercise_name, (50, 70), cv2.FONT_HERSHEY_SIMPLEX,
                        2, (100, 200, 255), 5)

            # AI form correction overlay
            if len(feedback_msgs) > 0:
                cv2.rectangle(img, (30, 200), (580, 200 + 50 * len(feedback_msgs)),
                              (0, 0, 255), cv2.FILLED)
                for i, msg in enumerate(feedback_msgs):
                    cv2.putText(img, msg, (50, 240 + i * 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)

                if time.time() - last_feedback_time > 2:
                    speak_async(feedback_msgs[0])
                    last_feedback_time = time.time()

            if exercise_name == "Pullups" and isinstance(counter, PullupCounter):
                cv2.putText(img, "Press R to recalibrate", (50, 120),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        else:
            img = cv2.flip(img, 1)
            cv2.rectangle(img, (430, 740), (1335, 620), (0, 255, 0), cv2.FILLED)
            cv2.putText(img, 'Take your position.', (440, 710), cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 255), 5)
        
        # FPS display (bottom right)
        cTime = time.time()
        fps = 1 / (cTime - pTime) if cTime != pTime else 0
        pTime = cTime
        cv2.putText(img, f'FPS: {int(fps)}', (1180, 740), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (255, 255, 255), 2)

        window_name = "Workout Tracker"
        cv2.imshow(window_name, img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        if exercise_name == "Pullups" and key == ord('r') and isinstance(counter, PullupCounter):
            counter.reset()
            continue
        if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
            break
    
    cap.release()
    cv2.destroyAllWindows()


# ---------------------------
# GUI Window (Tkinter)
# ---------------------------
def open_gui():

    root = tk.Tk()
    root.title("Workout Selector")
    root.geometry("450x300")
    root.resizable(False, False)

    title = tk.Label(root, text="Choose Your Exercise",
                     font=("Segoe UI", 20, "bold"))
    title.pack(pady=20)

    selected = tk.StringVar()
    selected.set("Pushups")

    dropdown = ttk.Combobox(
        root, textvariable=selected,
        values=["Pushups", "Squats", "Pullups"],
        font=("Segoe UI", 14), state="readonly", width=15
    )
    dropdown.pack(pady=20)

    def start():
        root.destroy()
        start_workout(selected.get())

    button = tk.Button(root, text="Start Workout",
                       font=("Segoe UI", 16, "bold"),
                       bg="#5a9", fg="white", width=20,
                       command=start)
    button.pack(pady=20)

    root.mainloop()


# ---------------------------
# START APP
# ---------------------------
open_gui()
