import math

def arm_length(lmList, side="left"):
    if len(lmList) < 17:
        return 0
    if side == "left":
        s, e, w = 11, 13, 15
    else:
        s, e, w = 12, 14, 16
    upper = math.hypot(lmList[s][1] - lmList[e][1], lmList[s][2] - lmList[e][2])
    fore = math.hypot(lmList[e][1] - lmList[w][1], lmList[e][2] - lmList[w][2])
    return upper + fore

def torso_size(lmList):
    """
    Returns (torso_height, torso_width, shoulder_center, hip_center)
    torso_height: euclidean distance between shoulder midpoint and hip midpoint (pixels)
    torso_width: distance between left/right shoulders (pixels)
    shoulder_center: (x,y)
    hip_center: (x,y)
    """
    if len(lmList) < 25:
        return None, None, None, None
    sx = (lmList[11][1] + lmList[12][1]) / 2.0
    sy = (lmList[11][2] + lmList[12][2]) / 2.0
    hx = (lmList[23][1] + lmList[24][1]) / 2.0
    hy = (lmList[23][2] + lmList[24][2]) / 2.0
    torso_h = math.hypot(sx - hx, sy - hy)
    torso_w = abs(lmList[11][1] - lmList[12][1])
    return torso_h, torso_w, (sx, sy), (hx, hy)

def get_angle(lmList, p1, p2, p3):
    x1, y1 = lmList[p1][1], lmList[p1][2]
    x2, y2 = lmList[p2][1], lmList[p2][2]
    x3, y3 = lmList[p3][1], lmList[p3][2]
    angle = math.degrees(math.atan2(y3 - y2, x3 - x2) - math.atan2(y1 - y2, x1 - x2))
    if angle < 0:
        angle += 360
    if angle > 180:
        angle = 360 - angle
    return angle

def check_pushup_form_normalized(lmList):
    feedback = []
    if len(lmList) < 25:
        return feedback

    left_len = arm_length(lmList, "left")
    right_len = arm_length(lmList, "right")
    L = (left_len + right_len) / 2 if left_len and right_len else 0
    if L < 1:
        return feedback

    shoulder_y = (lmList[11][2] + lmList[12][2]) / 2
    hip_y = (lmList[23][2] + lmList[24][2]) / 2
    if abs(shoulder_y - hip_y) > 0.35 * L:
        feedback.append("Keep your back straight!")

    left_elbow = get_angle(lmList, 11, 13, 15)
    right_elbow = get_angle(lmList, 12, 14, 16)
    if left_elbow < 60 or right_elbow < 60:
        feedback.append("Tuck your elbows in!")

    nose_y = lmList[0][2]
    if not (shoulder_y - 0.4 * L < nose_y < shoulder_y + 0.6 * L):
        feedback.append("Keep your head neutral!")

    shoulder_x = (lmList[11][1] + lmList[12][1]) / 2
    hip_x = (lmList[23][1] + lmList[24][1]) / 2
    spine_angle = math.degrees(math.atan2(shoulder_y - hip_y, shoulder_x - hip_x))
    if abs(10 - abs(spine_angle)) > 20:
        feedback.append("Avoid sagging or piking!")

    return feedback

def check_squat_form_normalized(lmList):
    feedback = []
    if len(lmList) < 33:
        return feedback

    torso_h, torso_w, shoulder_c, hip_c = torso_size(lmList)
    if torso_h is None or torso_h < 1:
        return feedback

    left_knee_x = lmList[26][1]
    left_ankle_x = lmList[28][1]
    right_knee_x = lmList[25][1]
    right_ankle_x = lmList[27][1]
    hip_width = abs(lmList[23][1] - lmList[24][1]) or (0.001 * torso_h)
    knee_thresh = 0.20 * hip_width
    if (left_knee_x - left_ankle_x) > knee_thresh or (right_knee_x - right_ankle_x) > knee_thresh:
        feedback.append("Try to keep knees from going too far past toes")

    shoulder_x = (lmList[11][1] + lmList[12][1]) / 2.0
    hip_x = (lmList[23][1] + lmList[24][1]) / 2.0
    if abs(shoulder_x - hip_x) > 0.18 * torso_h:
        feedback.append("Keep your back straight (avoid leaning forward)")

    knee_y = (lmList[25][2] + lmList[26][2]) / 2.0
    hip_y = hip_c[1]
    if hip_y < knee_y - 0.08 * torso_h:
        feedback.append("Go deeper (lower your hips)")

    return feedback

def check_pullup_form_normalized(lmList):
    feedback = []
    if len(lmList) < 25:
        return feedback

    torso_h, torso_w, shoulder_c, hip_c = torso_size(lmList)
    if torso_h is None or torso_h < 1:
        return feedback

    left_elbow = get_angle(lmList, 11, 13, 15)
    right_elbow = get_angle(lmList, 12, 14, 16)
    shoulder_y = shoulder_c[1]
    hip_y = hip_c[1]
    if abs(shoulder_y - hip_y) < 0.15 * torso_h:
        if left_elbow < 160 or right_elbow < 160:
            feedback.append("Fully extend your arms at the bottom")

    left_hip_x = lmList[23][1]
    right_hip_x = lmList[24][1]
    left_sh_x = lmList[11][1]
    right_sh_x = lmList[12][1]
    hip_center_x = (left_hip_x + right_hip_x) / 2.0
    sh_center_x = (left_sh_x + right_sh_x) / 2.0
    width = torso_w if torso_w and torso_w >= 1 else torso_h
    if width and abs(hip_center_x - sh_center_x) > 0.20 * width:
        feedback.append("Reduce swinging (keep body vertical)")

    return feedback
