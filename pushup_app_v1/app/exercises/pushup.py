# app/exercises/pushup.py
from ..detector import PoseDetector
import numpy as np
from .base import ExerciseBase
from ..detector import PoseDetector

class PushupCounter(ExerciseBase):
    def __init__(self):
        super().__init__("Pushups")

    def update(self, lmList):
        # use shoulder-elbow-wrist angle (avg left+right)
        try:
            left = PoseDetector.angle_from_points(lmList, 11, 13, 15)
            right = PoseDetector.angle_from_points(lmList, 12, 14, 16)
            angle = (left + right) / 2.0
        except Exception:
            return 0, self.count

        per = np.interp(angle, (40, 160), (100, 0))
        # state machine
        if per >= 95 and self.dir == 0:
            self.count += 0.5
            self.dir = 1
        if per <= 5 and self.dir == 1:
            self.count += 0.5
            self.dir = 0
        return int(per), int(self.count)
