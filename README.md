# Football Training System

## Project Overview
An intelligent football training system built on Raspberry Pi. It combines face recognition, ultrasonic distance measurement, goal detection, RGB LED/buzzer feedback, and supports real-time data reporting with Web/GUI displays.

![Web page showing live pitch info](docs/web_image.png)

## Quick Start
1) Clone and install dependencies
```bash
git clone <repository-url>
cd Football_Training_System
pip install -r requirements.txt
```
2) Configure paths and parameters: edit `config.py` as needed (uses relative paths by default).
3) Run:
- Full system (GUI + Web): `python Football_Training_System.py`
- Web only (no GUI): `python web_app.py --headless`
- Web only (skip hardware init): `python web_app.py --no-init`

## Documentation Map
- Hardware/installation/run guide: `docs/setup.md`
- Face capture & training: `docs/face-recognition.md`
- API docs & examples: `docs/api.md`
- Scalability & commercialization: `docs/ops.md`
- FAQ: `docs/faq.md`

## Key Features (Overview)
- Face recognition (LBPH), shooting distance detection, goal detection
- RGB LED + buzzer real-time feedback
- Real-time data Web API and leaderboard page
- Tkinter GUI for local training status/log display

## Project Structure
```
Football_Training_System/
├── Football_Training_System.py    # Main program
├── web_app.py                     # Web server
├── config.py                      # Path and parameter config
├── docs/                          # Documentation
├── templates/                     # Web templates
├── static/                        # Static assets
├── Opencv_recognition/            # Face capture/recognition
├── EXP_LED/ / PWM-Buzzer/ ...     # Hardware control modules
└── requirements.txt / LICENSE / .gitignore / README.md
```

## License
MIT License – see `LICENSE`.

## Contributing
Issues and PRs are welcome.