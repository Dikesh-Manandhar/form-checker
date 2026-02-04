# app/detector.py — MediaPipe wrapper with optional EMA smoothing
import mediapipe as mp
import cv2
import numpy as np
import math
from collections import deque

class PoseDetector:
    def __init__(self, min_detection_conf=0.6, min_tracking_conf=0.6, smooth=True, ema_alpha=0.4):
        self.mpPose = mp.solutions.pose
        self.pose = self.mpPose.Pose(
            static_image_mode=False,
            smooth_landmarks=smooth,
            min_detection_confidence=min_detection_conf,
            min_tracking_confidence=min_tracking_conf)
        self.draw = mp.solutions.drawing_utils
        self.ema_alpha = ema_alpha
        self.prev_kps = None

    def process(self, frame, draw_skeleton=True):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb)
        lmList = []
        if results.pose_landmarks:
            h, w = frame.shape[:2]
            for idx, lm in enumerate(results.pose_landmarks.landmark):
                lmList.append([idx, int(lm.x * w), int(lm.y * h), float(lm.visibility)])
            # smoothing (EMA) on x/y only
            if self.prev_kps is None:
                self.prev_kps = np.array([[kp[1], kp[2]] for kp in lmList], dtype=float)
            else:
                arr = np.array([[kp[1], kp[2]] for kp in lmList], dtype=float)
                self.prev_kps = self.ema_alpha * arr + (1 - self.ema_alpha) * self.prev_kps
                for i in range(len(lmList)):
                    lmList[i][1] = int(self.prev_kps[i,0])
                    lmList[i][2] = int(self.prev_kps[i,1])
            if draw_skeleton:
                self.draw.draw_landmarks(frame, results.pose_landmarks, self.mpPose.POSE_CONNECTIONS)
                # draw smoothed joints
                for kp in lmList:
                    cv2.circle(frame, (kp[1], kp[2]), 4, (0,255,0), cv2.FILLED)
        else:
            self.prev_kps = None
        return frame, lmList

    @staticmethod
    def angle_from_points(lmList, p1, p2, p3):
        # expects lmList entries: [id, x, y, v]
        x1, y1 = lmList[p1][1], lmList[p1][2]
        x2, y2 = lmList[p2][1], lmList[p2][2]
        x3, y3 = lmList[p3][1], lmList[p3][2]
        angle = math.degrees(math.atan2(y3 - y2, x3 - x2) - math.atan2(y1 - y2, x1 - x2))
        if angle < 0: angle += 360
        if angle > 180: angle = 360 - angle
        return angle
