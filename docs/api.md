# API 文档

Web 服务器默认运行在 `http://0.0.0.0:5000`（可在 `config.py` 调整）。

## 主要端点
| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 首页 |
| `/playground.html` | GET | 球场实时信息页面 |
| `/排名.html` | GET | 训练排名页面 |
| `/成员.html` | GET | 成员信息页面 |
| `/api/status` | GET | 系统状态 |
| `/api/real-time` | GET | 实时训练数据 |
| `/api/shooting-data` | GET | 射门数据 |
| `/api/goal-data` | GET | 进球数据 |
| `/api/training-summary` | GET | 训练摘要 |
| `/api/save-training-data` | POST | 保存训练数据 |

## 响应示例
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

## 提示
- 需要硬件/主程序初始化后，API 才返回实时数据；`--no-init` 模式下返回默认数据。
- 生产环境可考虑：鉴权、速率限制、HTTPS、跨域策略。>

