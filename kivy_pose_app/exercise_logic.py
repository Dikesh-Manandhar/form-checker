"""exercise_logic.py - FSM counters and normalized form assessment"""

import numpy as np
from collections import deque
from pose_utils import angle_at, torso_metrics, arm_length


class BaseCounter:
    def __init__(self):
        self.count = 0
        self.dir = 0  # 0 = start/down, 1 = up
        self.quality_history = deque(maxlen=30)

    def add_quality(self, score):
        self.quality_history.append(score)

    def quality_trend_declining(self, window=8, drop_thresh=0.15):
        if len(self.quality_history) < window:
            return False
        arr = np.array(self.quality_history)
        half = window // 2
        older = arr[:half].mean()
        newer = arr[-half:].mean()
        return (older - newer) > drop_thresh


class PushupCounter(BaseCounter):
    def __init__(self):
        super().__init__()

    def update(self, lm_list):
        issues = []
        if not lm_list:
            return 0.0, int(self.count), 0.0, ["No pose"]
        left_ang = angle_at(lm_list, 11, 13, 15)
        right_ang = angle_at(lm_list, 12, 14, 16)
        angle = (left_ang + right_ang) / 2.0
        per = np.interp(angle, (40, 160), (100, 0))
        if per >= 92 and self.dir == 0:
            self.count += 0.5
            self.dir = 1
        if per <= 8 and self.dir == 1:
            self.count += 0.5
            self.dir = 0

        L = (arm_length(lm_list, "left") + arm_length(lm_list, "right")) / 2.0
        quality = 1.0
        sh_y = (lm_list[11][2] + lm_list[12][2]) / 2.0
        hip_y = (lm_list[23][2] + lm_list[24][2]) / 2.0
        if L > 0:
            if abs(sh_y - hip_y) > 0.35 * L:
                issues.append("back_misaligned")
                quality -= 0.25
            nose_y = lm_list[0][2]
            if not (sh_y - 0.4 * L < nose_y < sh_y + 0.6 * L):
                issues.append("head_misaligned")
                quality -= 0.1
        if left_ang < 60 or right_ang < 60:
            issues.append("elbows_flare")
            quality -= 0.25
        shoulder_x = (lm_list[11][1] + lm_list[12][1]) / 2.0
        hip_x = (lm_list[23][1] + lm_list[24][1]) / 2.0
        spine_angle = abs(np.degrees(np.arctan2(sh_y - hip_y, shoulder_x - hip_x)))
        if abs(10 - spine_angle) > 20:
            issues.append("torso_tilt")
            quality -= 0.2
        quality = float(np.clip(quality, 0.0, 1.0))
        self.add_quality(quality)
        return float(per), int(self.count), quality, issues


class SquatCounter(BaseCounter):
    def __init__(self):
        super().__init__()

    def update(self, lm_list):
        issues = []
        if not lm_list:
            return 0.0, int(self.count), 0.0, ["No pose"]
        angle = angle_at(lm_list, 24, 26, 28)
        per = np.interp(angle, (60, 170), (100, 0))
        if per >= 92 and self.dir == 0:
            self.count += 0.5
            self.dir = 1
        if per <= 8 and self.dir == 1:
            self.count += 0.5
            self.dir = 0
        t = torso_metrics(lm_list)
        quality = 1.0
        if t:
            torso_h, torso_w, shoulder_c, hip_c = t
            hip_width = torso_w if torso_w > 1 else torso_h * 0.3
            left_knee_x = lm_list[26][1]
            left_ankle_x = lm_list[28][1]
            right_knee_x = lm_list[25][1]
            right_ankle_x = lm_list[27][1]
            if hip_width:
                if (left_knee_x - left_ankle_x) / hip_width > 0.25 or (right_knee_x - right_ankle_x) / hip_width > 0.25:
                    issues.append("knees_forward")
                    quality -= 0.25
            knee_y = (lm_list[25][2] + lm_list[26][2]) / 2.0
            hip_y = hip_c[1]
            if hip_y < knee_y - 0.08 * torso_h:
                issues.append("insufficient_depth")
                quality -= 0.25
            if abs(shoulder_c[0] - hip_c[0]) > 0.18 * torso_h:
                issues.append("lean_forward")
                quality -= 0.2
        quality = float(np.clip(quality, 0.0, 1.0))
        self.add_quality(quality)
        return float(per), int(self.count), quality, issues


class PullupCounter(BaseCounter):
    def __init__(self, min_span=80):
        super().__init__()
        self.top_y = None
        self.bottom_y = None
        self.locked = False
        self.prev_display = None
        self.min_span = min_span

    def reset(self):
        self.top_y = None
        self.bottom_y = None
        self.locked = False
        self.prev_display = None
        self.dir = 0

    def update(self, lm_list):
        issues = []
        if not lm_list:
            return 0.0, int(self.count), 0.0, ["No pose"]
        shoulder_y = (lm_list[11][2] + lm_list[12][2]) / 2.0
        if not self.locked:
            if self.top_y is None or shoulder_y < self.top_y:
                self.top_y = shoulder_y
            if self.bottom_y is None or shoulder_y > self.bottom_y:
                self.bottom_y = shoulder_y
            if self.top_y is not None and self.bottom_y is not None:
                if (self.bottom_y - self.top_y) >= (self.min_span * 1.1):
                    self.locked = True
        if self.top_y is None or self.bottom_y is None:
            return 0.0, int(self.count), 0.0, []
        span = max(self.bottom_y - self.top_y, self.min_span)
        per_raw = np.interp(shoulder_y, [self.top_y, self.top_y + span], [100, 0])
        per_raw = float(np.clip(per_raw, 0, 100))
        if self.prev_display is None:
            display = per_raw
        else:
            display = 0.5 * self.prev_display + 0.5 * per_raw
        self.prev_display = display
        if per_raw >= 90 and self.dir == 0:
            self.count += 0.5
            self.dir = 1
        if per_raw <= 10 and self.dir == 1:
            self.count += 0.5
            self.dir = 0
        quality = 1.0
        t = torso_metrics(lm_list)
        if t:
            torso_h, torso_w, shoulder_c, hip_c = t
            left_elbow = angle_at(lm_list, 11, 13, 15)
            right_elbow = angle_at(lm_list, 12, 14, 16)
            if per_raw <= 15 and (left_elbow < 160 or right_elbow < 160):
                issues.append("no_full_extension")
                quality -= 0.25
            width = torso_w if torso_w > 1 else torso_h
            if width and abs(shoulder_c[0] - hip_c[0]) > 0.2 * width:
                issues.append("swinging")
                quality -= 0.25
        quality = float(np.clip(quality, 0.0, 1.0))
        self.add_quality(quality)
        return float(display), int(self.count), quality, issues
