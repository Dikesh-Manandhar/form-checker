[app]
title = Pose Coach
domain = org.example
author = PoseCoach
version = 0.1.0
package.name = posecoach
package.domain = org.posecoach
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt
orientation = portrait
fullscreen = 0
log_level = 1
requirements = python3,kivy,opencv-python,mediapipe,numpy,pyttsx3
android.permissions = CAMERA,RECORD_AUDIO,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.minapi = 24
android.sdk = 33
android.ndk = 25b
android.archs = arm64-v8a armeabi-v7a
android.allow_backup = True

[pbuildozer]
log_level = 2
