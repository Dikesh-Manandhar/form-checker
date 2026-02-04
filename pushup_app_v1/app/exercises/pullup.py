# app/exercises/pullup.py
from .base import ExerciseBase
import numpy as np
from ..detector import PoseDetector

class PullupCounter(ExerciseBase):
    def __init__(self, min_span=60):
        super().__init__("Pullups")
        self.top_y = None
        self.bottom_y = None
        self.locked = False
        self.min_span = min_span
        self.prev_display_per = None

    def update(self, lmList):
        # Use shoulder y (left shoulder index 11)
        try:
            y = lmList[11][2]
        except Exception:
            return 0.0, self.count

        if not self.locked:
            if self.top_y is None or y < self.top_y: self.top_y = y
            if self.bottom_y is None or y > self.bottom_y: self.bottom_y = y
            if self.top_y is not None and self.bottom_y is not None:
                if (self.bottom_y - self.top_y) >= (self.min_span * 1.2):
                    self.locked = True

        if self.top_y is None or self.bottom_y is None:
            return 0.0, int(self.count)

        top = self.top_y
        bottom = self.bottom_y
        if bottom - top < self.min_span:
            top = bottom - self.min_span

        per_raw = np.interp(y, [top, bottom], [100, 0])
        per_raw = float(np.clip(per_raw, 0, 100))
        if self.prev_display_per is None:
            display_per = per_raw
        else:
            display_per = 0.5 * self.prev_display_per + 0.5 * per_raw
        self.prev_display_per = display_per

        # rep FSM on raw data
        if per_raw >= 90 and self.dir == 0:
            self.count += 0.5
            self.dir = 1
        if per_raw <= 10 and self.dir == 1:
            self.count += 0.5
            self.dir = 0

        return float(display_per), int(self.count)

    def reset(self):
        self.top_y = None
        self.bottom_y = None
        self.prev_display_per = None
        self.locked = False
        self.dir = 0
