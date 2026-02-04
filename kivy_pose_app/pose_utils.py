"""pose_utils.py - helpers for pose processing"""

import math
import numpy as np

EMA_ALPHA = 0.45  # smoothing factor for landmark jitter


def ema_smooth(prev, cur, alpha=EMA_ALPHA):
    """Apply exponential moving average to landmark array (N,2)."""
    if prev is None:
        return cur.copy()
    return alpha * cur + (1.0 - alpha) * prev


def landmarks_to_list(results, width, height):
    """Convert MediaPipe results to [[id, x_px, y_px, score], ...]."""
    if not results.pose_landmarks:
        return []
    output = []
    for idx, lm in enumerate(results.pose_landmarks.landmark):
        output.append([idx, int(lm.x * width), int(lm.y * height), float(lm.visibility)])
    return output


def torso_metrics(lm_list):
    """Return torso height/width and shoulder/hip centers, or None if unavailable."""
    if len(lm_list) <= max(11, 12, 23, 24):
        return None
    sx = (lm_list[11][1] + lm_list[12][1]) / 2.0
    sy = (lm_list[11][2] + lm_list[12][2]) / 2.0
    hx = (lm_list[23][1] + lm_list[24][1]) / 2.0
    hy = (lm_list[23][2] + lm_list[24][2]) / 2.0
    torso_h = math.hypot(sx - hx, sy - hy)
    torso_w = abs(lm_list[11][1] - lm_list[12][1])
    return torso_h, torso_w, (sx, sy), (hx, hy)


def angle_at(lm_list, p1, p2, p3):
    """Return the angle (0-180 deg) at p2 formed by p1-p2-p3."""
    x1, y1 = lm_list[p1][1], lm_list[p1][2]
    x2, y2 = lm_list[p2][1], lm_list[p2][2]
    x3, y3 = lm_list[p3][1], lm_list[p3][2]
    ang = math.degrees(math.atan2(y3 - y2, x3 - x2) - math.atan2(y1 - y2, x1 - x2))
    if ang < 0:
        ang += 360
    if ang > 180:
        ang = 360 - ang
    return ang


def arm_length(lm_list, side="left"):
    """Compute upper+forearm length for normalization (stable when body is horizontal)."""
    if len(lm_list) <= 16:
        return 0.0
    if side == "left":
        s, e, w = 11, 13, 15
    else:
        s, e, w = 12, 14, 16
    upper = math.hypot(lm_list[s][1] - lm_list[e][1], lm_list[s][2] - lm_list[e][2])
    fore = math.hypot(lm_list[e][1] - lm_list[w][1], lm_list[e][2] - lm_list[w][2])
    return upper + fore
