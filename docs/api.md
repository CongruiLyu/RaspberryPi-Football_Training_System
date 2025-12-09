# API Reference

The web server runs at `http://0.0.0.0:5000` by default (configurable in `config.py`).

## Main Endpoints
| Endpoint | Method | Description |
|------|------|------|
| `/` | GET | Home |
| `/playground.html` | GET | Live pitch info page |
| `/排名.html` | GET | Training leaderboard page |
| `/成员.html` | GET | Member info page |
| `/api/status` | GET | System status |
| `/api/real-time` | GET | Real-time training data |
| `/api/shooting-data` | GET | Shooting data |
| `/api/goal-data` | GET | Goal data |
| `/api/training-summary` | GET | Training summary |
| `/api/save-training-data` | POST | Save training data |

## Sample Response
**GET /api/real-time**
```json
{
  "system_running": true,
  "training_active": true,
  "face_recognized": true,
  "face_recognized_player": "zhangtaiwen",
  "goal_count": 5,
  "current_distance": 1.25,
  "shooting_distances": [1.5, 1.3, 1.2, 1.4, 1.25],
  "total_shots": 5,
  "latest_shooting_distance": 1.25,
  "training_duration": "00:05:30",
  "timestamp": "2024-01-01 12:00:00"
}
```

## Notes
- Real-time data requires hardware/main program initialization; `--no-init` mode returns default data.
- For production: consider auth, rate limiting, HTTPS, and CORS policy.

