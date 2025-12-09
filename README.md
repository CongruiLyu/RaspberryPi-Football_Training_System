# 足球训练系统

## 项目简介
基于树莓派的智能足球训练系统，融合人脸识别、超声波测距、进球检测、LED/蜂鸣器反馈，支持实时数据上报与 Web/GUI 展示。

![球场实时信息web页面](docs/web_image.png)

## 快速开始
1) 克隆并安装依赖
```bash
git clone <repository-url>
cd Football_Training_System
pip install -r requirements.txt
```
2) 配置路径与参数：按需编辑 `config.py`（默认使用相对路径）。
3) 运行：
- 完整系统（GUI+Web）：`python Football_Training_System.py`
- 仅 Web（无 GUI）：`python web_app.py --headless`
- 仅 Web（不初始化硬件）：`python web_app.py --no-init`

## 目录导航
- 硬件/安装/运行指南：`docs/setup.md`
- 人脸采集与训练：`docs/face-recognition.md`
- API 文档与示例：`docs/api.md`
- 可拓展与商业化：`docs/ops.md`
- 常见问题：`docs/faq.md`

## 核心特性（概览）
- 人脸识别（LBPH）、射门距离检测、进球检测
- RGB LED + 蜂鸣器实时反馈
- 实时数据 Web API 与排行榜页面
- Tkinter GUI 本地显示训练状态/日志

## 项目结构
```
Football_Training_System/
├── Football_Training_System.py    # 主程序
├── web_app.py                     # Web 服务器
├── config.py                      # 路径与参数配置
├── docs/                          # 文档
├── templates/                     # Web 模板
├── static/                        # 静态资源
├── Opencv_recognition/            # 人脸采集/识别
├── EXP_LED/ / PWM-Buzzer/ ...     # 硬件控制模块
└── requirements.txt / LICENSE / .gitignore / README.md
```

## 许可证
本项目采用 MIT 许可证 - 详见 `LICENSE`。

## 贡献
欢迎提交 Issue 和 PR。