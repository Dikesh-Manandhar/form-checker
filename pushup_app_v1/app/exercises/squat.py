# app/exercises/squat.py
from .base import ExerciseBase
from ..detector import PoseDetector
import numpy as np

class SquatCounter(ExerciseBase):
    def __init__(self):
        super().__init__("Squats")

    def update(self, lmList):
        # hip-knee-ankle angle using right side (26 hip? MediaPipe index: 24-hip,26-knee,28-ankle)
        try:
            angle = PoseDetector.angle_from_points(lmList, 24, 26, 28)
        except Exception:
            return 0, self.count

        per = np.interp(angle, (60, 170), (100, 0))
        if per >= 95 and self.dir == 0:
            self.count += 0.5
            self.dir = 1
        if per <= 5 and self.dir == 1:
            self.count += 0.5
            self.dir = 0
        return int(per), int(self.count)
