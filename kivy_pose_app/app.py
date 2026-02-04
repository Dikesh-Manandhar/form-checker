"""app.py - Kivy entry point for the mobile pose coach"""

import os
import time
import threading

import cv2
import mediapipe as mp
import numpy as np
from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.graphics.texture import Texture

from pose_utils import ema_smooth, landmarks_to_list
from exercise_logic import PushupCounter, SquatCounter, PullupCounter
from voice_feedback import make_feedback, maybe_speak_once
from tracker import log_session, estimate_calories, current_streak


class CameraStream:
    """Background OpenCV capture feeding frames to the UI."""

    def __init__(self, source=0, width=1280, height=720):
        self.source = source
        self.width = width
        self.height = height
        self.cap = None
        self.running = False
        self.frame = None
        self.lock = threading.Lock()

    def start(self):
        self.cap = cv2.VideoCapture(self.source)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.running = True
        threading.Thread(target=self._reader, daemon=True).start()

    def _reader(self):
        while self.running and self.cap:
            ret, frame = self.cap.read()
            if not ret:
                time.sleep(0.01)
                continue
            frame = cv2.resize(frame, (self.width, self.height))
            with self.lock:
                self.frame = frame
        self.frame = None

    def get_frame(self):
        with self.lock:
            if self.frame is None:
                return None
            return self.frame.copy()

    def stop(self):
        self.running = False
        if self.cap:
            self.cap.release()
            self.cap = None


class PoseProcessor:
    def __init__(self):
        self.pose = mp.solutions.pose.Pose(min_detection_confidence=0.6, min_tracking_confidence=0.6)
        self._smoothed = None

    def process(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb)
        lm_list = landmarks_to_list(results, frame.shape[1], frame.shape[0])
        if lm_list:
            arr = np.array([[kp[1], kp[2]] for kp in lm_list], dtype=float)
            self._smoothed = ema_smooth(self._smoothed, arr)
            for i in range(len(lm_list)):
                lm_list[i][1] = int(self._smoothed[i, 0])
                lm_list[i][2] = int(self._smoothed[i, 1])
        return results, lm_list


class WorkoutController:
    def __init__(self, screen):
        self.screen = screen
        self.camera = CameraStream()
        self.processor = PoseProcessor()
        self.counter = None
        self.exercise = "Pushups"
        self.running = False
        self._update_event = None
        self.start_time = None
        self.last_phrase = ""

    def start(self, exercise_name):
        if self.running:
            return
        self.exercise = exercise_name
        self.counter = {
            "Pushups": PushupCounter(),
            "Squats": SquatCounter(),
            "Pullups": PullupCounter(),
        }.get(exercise_name, PushupCounter())
        self.camera.start()
        self.running = True
        self.start_time = time.time()
        self._update_event = Clock.schedule_interval(self._update, 1 / 30.0)

    def stop(self):
        if not self.running:
            return
        self.running = False
        if self._update_event:
            self._update_event.cancel()
            self._update_event = None
        self.camera.stop()
        duration = time.time() - self.start_time if self.start_time else 0
        reps = int(self.counter.count) if self.counter else 0
        calories = estimate_calories(self.exercise, reps, duration)
        log_session(self.exercise, reps, duration, calories)
        streak = current_streak()
        self.screen.set_summary(reps, duration, calories, streak)

    def _update(self, dt):
        frame = self.camera.get_frame()
        if frame is None:
            return
        results, lm_list = self.processor.process(frame)
        if lm_list:
            per, cnt, quality, issues = self.counter.update(lm_list)
        else:
            per, cnt, quality, issues = 0.0, int(self.counter.count), 0.0, ["No pose"]
        phrase = make_feedback(self.exercise, quality, issues, self.counter.quality_trend_declining())
        maybe_speak_once(phrase)
        self.last_phrase = phrase
        self.screen.update_stats(cnt, per, phrase)
        annotated = frame.copy()
        if results.pose_landmarks:
            mp.solutions.drawing_utils.draw_landmarks(
                annotated, results.pose_landmarks, mp.solutions.pose.POSE_CONNECTIONS
            )
        self.screen.update_texture(annotated)


class WorkoutScreen(BoxLayout):
    controller = None

    def on_kv_post(self, base_widget):
        self.controller = WorkoutController(self)

    def start_session(self):
        exercise = self.ids.exercise_spinner.text
        self.controller.start(exercise)
        self.ids.status_label.text = "Session running..."

    def stop_session(self):
        self.controller.stop()
        self.ids.status_label.text = "Session stopped"

    def update_stats(self, count, percent, phrase):
        self.ids.count_label.text = f"Reps: {int(count)}"
        self.ids.percent_label.text = f"Range: {percent:5.1f}%"
        self.ids.feedback_label.text = phrase

    def update_texture(self, frame):
        buf = frame[::-1].flatten()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt="bgr")
        texture.blit_buffer(buf, colorfmt="bgr", bufferfmt="ubyte")
        texture.flip_vertical()
        self.ids.preview.texture = texture

    def set_summary(self, reps, duration, calories, streak):
        self.ids.feedback_label.text = (
            f"Session saved — reps:{reps} time:{int(duration)}s cal:{calories:.1f} streak:{streak}d"
        )


class PoseCoachApp(App):
    def build(self):
        from kivy.lang import Builder

        kv_path = os.path.join(os.path.dirname(__file__), "main.kv")
        Builder.load_file(kv_path)
        return WorkoutScreen()


if __name__ == "__main__":
    PoseCoachApp().run()
