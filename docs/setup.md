# Installation and Run Guide

## Hardware Requirements
- Raspberry Pi (Raspberry Pi 4 recommended)
- USB camera
- HC-SR04 ultrasonic sensor
- Reed switch sensor
- RGB LED module
- Passive buzzer
- Button switch

### GPIO Pin Mapping (physical pins)
| Function | Physical Pin | BCM Pin | Description |
|------|---------|---------|------|
| Toggle button | 11 | GPIO17 | Start/stop training |
| Ultrasonic TRIG | 7  | GPIO4  | Send trigger signal |
| Ultrasonic ECHO | 12 | GPIO18 | Receive echo signal |
| Reed switch | 35 | GPIO19 | Goal detection |
| RGB LED Red | 16 | GPIO23 | LED control |
| RGB LED Green | 18 | GPIO24 | LED control |
| RGB LED Blue | 33 | GPIO13 | LED control |
| Buzzer | 37 | GPIO26 | Sound output |

## Software Dependencies
- Python 3.7+
- RPi.GPIO (GPIO control)
- opencv-python / opencv-contrib-python (vision & face recognition)
- Flask (Web service)
- numpy (numerical computing)
- tkinter (GUI, usually bundled with Python)

Install:
```bash
pip install -r requirements.txt
```

## Configure Paths
Edit `config.py` (relative paths work by default):
```python
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACE_CASCADE_PATH = os.path.join(BASE_DIR, 'Opencv_recognition', 'face-collect', 'haarcascade_frontalface_alt.xml')
FACE_MODEL_PATH   = os.path.join(BASE_DIR, 'Opencv_recognition', 'opencv-recognition', 'models', 'trainer.yml')
FACE_LIST_PATH    = os.path.join(BASE_DIR, 'Opencv_recognition', 'opencv-recognition', 'face_list.txt')
FACE_DATA_DIR     = os.path.join(BASE_DIR, 'Opencv_recognition', 'face-collect', 'datas')
```

## Run Modes
- Full system (GUI + Web): `python Football_Training_System.py`
- Web only (no GUI): `python web_app.py --headless`
- Web only (skip hardware init): `python web_app.py --no-init`

## Controls and Indicators
- Button: press during training to end the current session
- LED: Blue = training; Green blinking = goal; Off = standby/ended

