# 安装与运行指南

## 硬件要求
- 树莓派（推荐 Raspberry Pi 4）
- USB 摄像头
- HC-SR04 超声波传感器
- 干簧管传感器
- RGB LED 模块
- 无源蜂鸣器
- 按钮开关

### GPIO 引脚配置（物理引脚）
| 功能 | 物理引脚 | BCM 引脚 | 说明 |
|------|---------|---------|------|
| 开关按钮 | 11 | GPIO17 | 控制训练开始/结束 |
| 超声波 TRIG | 7  | GPIO4  | 发送触发信号 |
| 超声波 ECHO | 12 | GPIO18 | 接收回波信号 |
| 干簧管 | 35 | GPIO19 | 检测进球 |
| RGB LED 红 | 16 | GPIO23 | LED 控制 |
| RGB LED 绿 | 18 | GPIO24 | LED 控制 |
| RGB LED 蓝 | 33 | GPIO13 | LED 控制 |
| 蜂鸣器 | 37 | GPIO26 | 音效输出 |

## 软件依赖
- Python 3.7+
- RPi.GPIO（GPIO 控制）
- opencv-python / opencv-contrib-python（视觉与人脸识别）
- Flask（Web 服务）
- numpy（数值计算）
- tkinter（GUI，通常随 Python 安装）

安装：
```bash
pip install -r requirements.txt
```

## 配置路径
编辑 `config.py`（默认相对路径即可）：
```python
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACE_CASCADE_PATH = os.path.join(BASE_DIR, 'Opencv_recognition', 'face-collect', 'haarcascade_frontalface_alt.xml')
FACE_MODEL_PATH   = os.path.join(BASE_DIR, 'Opencv_recognition', 'opencv-recognition', 'models', 'trainer.yml')
FACE_LIST_PATH    = os.path.join(BASE_DIR, 'Opencv_recognition', 'opencv-recognition', 'face_list.txt')
FACE_DATA_DIR     = os.path.join(BASE_DIR, 'Opencv_recognition', 'face-collect', 'datas')
```

## 运行方式
- 完整系统（GUI + Web）：`python Football_Training_System.py`
- 仅 Web（无 GUI）：`python web_app.py --headless`
- 仅 Web（不初始化硬件）：`python web_app.py --no-init`

## 控制与指示
- 按钮：训练中按下可结束当前训练
- LED：蓝色=训练中；绿色闪烁=进球；关闭=待机/结束

