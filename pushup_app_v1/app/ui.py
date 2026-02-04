# app/ui.py — Tkinter GUI and workout runner
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from .detector import PoseDetector
from .exercises.pushup import PushupCounter
from .exercises.squat import SquatCounter
from .exercises.pullup import PullupCounter
from .analytics import init_db, log_workout, summary_last_n, current_streak
from .tts import speak_async
from .form_checks import (
    check_pushup_form_normalized,
    check_squat_form_normalized,
    check_pullup_form_normalized,
)
import cv2
import time
import numpy as np
import threading
import os

# init DB
init_db()

def open_gui():
    root = tk.Tk()
    root.title("Workout Selector - Pushup App V1")
    root.geometry("480x360")
    root.resizable(False, False)

    title = tk.Label(root, text="Choose Exercise", font=("Segoe UI", 18, "bold"))
    title.pack(pady=18)

    selected = tk.StringVar(value="Pushups")
    combo = ttk.Combobox(root, textvariable=selected, values=["Pushups","Squats","Pullups"], state="readonly", font=("Segoe UI", 12))
    combo.pack(pady=10)

    def start():
        root.withdraw()
        exercise = selected.get()
        runner = WorkoutRunner(exercise, root)
        runner.start()

    start_btn = tk.Button(root, text="Start Workout", command=start, bg="#2b9", fg="white", font=("Segoe UI", 12, "bold"))
    start_btn.pack(pady=12, ipadx=8, ipady=6)

    def show_summary():
        items = summary_last_n(10)
        s = ""
        for it in items:
            s += f"{it['time']}  {it['exercise']}  reps:{it['reps']} dur:{int(it['duration'])}s\n"
        messagebox.showinfo("Recent Workouts", s or "No workouts logged")

    sum_btn = tk.Button(root, text="Recent Workouts", command=show_summary)
    sum_btn.pack(pady=6)

    def show_streak():
        stk = current_streak()
        messagebox.showinfo("Streak", f"Current streak: {stk} days")

    streak_btn = tk.Button(root, text="Show Streak", command=show_streak)
    streak_btn.pack(pady=6)

    root.mainloop()


class WorkoutRunner:
    def __init__(self, exercise_name, parent_root):
        self.exercise_name = exercise_name
        self.root = parent_root
        self.detector = PoseDetector()
        self.cap = None
        self.counter = None
        self.running = False
        self.start_time = None

        if exercise_name == "Pushups":
            from .exercises.pushup import PushupCounter
            self.counter = PushupCounter()
        elif exercise_name == "Squats":
            from .exercises.squat import SquatCounter
            self.counter = SquatCounter()
        elif exercise_name == "Pullups":
            from .exercises.pullup import PullupCounter
            self.counter = PullupCounter()

    def _video_loop(self):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            messagebox.showerror("Camera Error", "Unable to open webcam.")
            self.root.deiconify()
            return
        self.cap = cap
        pTime = 0
        last_feedback_time = 0
        self.running = True
        self.start_time = time.time()

        while self.running:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.resize(frame, (1280, 720))
            frame, lmList = self.detector.process(frame, draw_skeleton=True)

            if len(lmList) >= 33:
                # update counter based on exercise
                if self.exercise_name == "Pushups":
                    per, cnt = self.counter.update(lmList)
                    feedback_msgs = check_pushup_form_normalized(lmList)
                elif self.exercise_name == "Squats":
                    per, cnt = self.counter.update(lmList)
                    feedback_msgs = check_squat_form_normalized(lmList)
                else:  # Pullups
                    per, cnt = self.counter.update(lmList)
                    feedback_msgs = check_pullup_form_normalized(lmList)
            else:
                per, cnt = 0, int(self.counter.count) if self.counter else 0
                feedback_msgs = []

            # draw overlay: exercise name, count, per bar, feedback
            disp = frame.copy()
            # flip for user view
            disp = cv2.flip(disp, 1)
            cv2.rectangle(disp, (8,6), (360,90), (0,255,0), -1)
            cv2.putText(disp, f'{self.exercise_name}', (16,36), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,0,0), 2)
            cv2.putText(disp, f'Count: {int(cnt)}', (16,72), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (0,0,0), 3)

            # progress bar
            bar_x1, bar_x2 = 1180, 1255
            cv2.rectangle(disp, (bar_x1, 80), (bar_x2, 600), (0,0,255), 3)
            bar_y = int(np.interp(per, (0,100), (600, 80)))
            color = (0,255,0) if per>=95 or per <=5 else (0,0,255)
            cv2.rectangle(disp, (bar_x1, bar_y), (bar_x2, 600), color, -1)
            cv2.putText(disp, f'{per:4.0f}%', (bar_x1-10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

            # show feedback box
            if feedback_msgs:
                cv2.rectangle(disp, (30, 110), (620, 110 + 36*len(feedback_msgs)), (0,0,255), -1)
                for i, m in enumerate(feedback_msgs):
                    cv2.putText(disp, m, (40, 140 + i*36), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,255,255), 2)
                # voice rate limit
                if time.time() - last_feedback_time > 2.0:
                    speak_async(feedback_msgs[0])
                    last_feedback_time = time.time()

            # FPS
            cv2.putText(disp, f'FPS: {int(1/(time.time()-pTime)) if pTime else 0}', (1120, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
            pTime = time.time()

            cv2.imshow("Pushup App - Workout", disp)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            if self.exercise_name == "Pullups" and key == ord('r') and hasattr(self.counter, "reset"):
                self.counter.reset()

        # finish
        duration = time.time() - self.start_time if self.start_time else 0
        # log workout summary
        log_workout(self.exercise_name, int(self.counter.count), duration)
        self.cap = None
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        self.root.deiconify()

    def start(self):
        # run the video loop in a thread to keep UI responsive
        t = threading.Thread(target=self._video_loop, daemon=True)
        t.start()
