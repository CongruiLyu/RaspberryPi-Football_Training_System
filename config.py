# -*- coding: utf-8 -*-
"""
足球训练系统配置文件
用于统一管理项目路径和配置参数
"""
import os

# 项目根目录（相对于config.py的位置）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ========== 人脸识别相关路径 ==========
# 人脸检测器（Haar Cascade）
FACE_CASCADE_PATH = os.path.join(
    BASE_DIR, 
    'Opencv_recognition', 
    'face-collect', 
    'haarcascade_frontalface_alt.xml'
)

# 人脸识别模型（LBPH）
FACE_MODEL_PATH = os.path.join(
    BASE_DIR, 
    'Opencv_recognition', 
    'opencv-recognition', 
    'models', 
    'trainer.yml'
)

# 人脸字典文件
FACE_LIST_PATH = os.path.join(
    BASE_DIR, 
    'Opencv_recognition', 
    'opencv-recognition', 
    'face_list.txt'
)

# 人脸数据集目录
FACE_DATA_DIR = os.path.join(
    BASE_DIR, 
    'Opencv_recognition', 
    'face-collect', 
    'datas'
)

# ========== Web服务器配置 ==========
WEB_HOST = '0.0.0.0'  # 监听所有网络接口
WEB_PORT = 5000        # Web服务器端口

# ========== 摄像头配置 ==========
CAMERA_INDEX = 0       # 摄像头设备索引（通常是0）
CAMERA_WIDTH = 640     # 摄像头分辨率宽度
CAMERA_HEIGHT = 480    # 摄像头分辨率高度

# ========== 距离检测参数 ==========
DISTANCE_CHANGE_THRESHOLD = 0.05    # 距离快速减小的阈值（米）
STABLE_THRESHOLD = 0.02             # 距离稳定的阈值（米）
STABLE_REQUIRED_COUNT = 3           # 需要连续稳定的次数
SHOOTING_COOLDOWN_COUNT = 10        # 射门后冷却期计数
LARGE_CHANGE_THRESHOLD = 0.08       # 大幅减小阈值（米）
INITIALIZATION_STABLE_REQUIRED = 6   # 初始化需要连续稳定的次数
DISTANCE_BUFFER_SIZE = 2            # 距离缓冲区大小

# ========== 进球检测参数 ==========
REED_COOLDOWN_TIME = 2.0            # 干簧管冷却期（秒），用于区分进球和拿球

# ========== 人脸识别参数 ==========
FACE_CONFIDENCE_THRESHOLD = 100     # 人脸识别置信度阈值（小于此值才认为识别成功）

# ========== 调试模式 ==========
DEBUG_MODE = False                  # 是否启用调试模式

