# -*- coding: utf-8 -*-
"""
Configuration for the Football Training System.
Centralizes project paths and parameter settings.
"""
import os

# Project root (relative to config.py)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ========== Face recognition paths ==========
# Face detector (Haar Cascade)
FACE_CASCADE_PATH = os.path.join(
    BASE_DIR, 
    'Opencv_recognition', 
    'face-collect', 
    'haarcascade_frontalface_alt.xml'
)

# Face recognition model (LBPH)
FACE_MODEL_PATH = os.path.join(
    BASE_DIR, 
    'Opencv_recognition', 
    'opencv-recognition', 
    'models', 
    'trainer.yml'
)

# Face dictionary file
FACE_LIST_PATH = os.path.join(
    BASE_DIR, 
    'Opencv_recognition', 
    'opencv-recognition', 
    'face_list.txt'
)

# Face dataset directory
FACE_DATA_DIR = os.path.join(
    BASE_DIR, 
    'Opencv_recognition', 
    'face-collect', 
    'datas'
)

# ========== Web server config ==========
WEB_HOST = '0.0.0.0'  # Listen on all interfaces
WEB_PORT = 5000        # Web server port

# ========== Camera config ==========
CAMERA_INDEX = 0       # Camera device index (usually 0)
CAMERA_WIDTH = 640     # Camera resolution width
CAMERA_HEIGHT = 480    # Camera resolution height

# ========== Distance detection params ==========
DISTANCE_CHANGE_THRESHOLD = 0.05    # Threshold for rapid decrease (meters)
STABLE_THRESHOLD = 0.02             # Stability threshold (meters)
STABLE_REQUIRED_COUNT = 3           # Required consecutive stable readings
SHOOTING_COOLDOWN_COUNT = 10        # Cooldown counts after a shot
LARGE_CHANGE_THRESHOLD = 0.08       # Large drop threshold (meters)
INITIALIZATION_STABLE_REQUIRED = 6   # Stable readings required during init
DISTANCE_BUFFER_SIZE = 2            # Distance buffer size

# ========== Goal detection params ==========
REED_COOLDOWN_TIME = 2.0            # Reed switch cooldown (s) to distinguish goal vs pick-up

# ========== Face recognition params ==========
FACE_CONFIDENCE_THRESHOLD = 100     # Confidence threshold; lower = better

# ========== Debug mode ==========
DEBUG_MODE = False                  # Enable verbose/debug behavior

