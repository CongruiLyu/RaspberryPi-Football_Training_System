# 常见问题

## 摄像头无法打开
检查连接与权限：
```bash
lsusb              # 查看 USB 设备
sudo chmod 666 /dev/video0
```

## GPIO 权限错误
需要 root 或加入 gpio 组：
```bash
sudo usermod -a -G gpio $USER
# 重新登录后生效
```

## 人脸识别失败
- 确保每人有足够样本（≥3-5 张）。
- 检查 `face_list.txt` 格式是否正确。
- 确认模型文件存在且路径与 `config.py` 一致。

## Web 服务器无法访问
- 检查防火墙/端口占用（默认 5000）。
- 查看设备 IP：`hostname -I`

## 距离测量不准确
- 检查超声波传感器连接和安装角度。
- 确认测量范围在 2cm-3m 内。

## 路径与配置
- 所有关键路径与参数集中在 `config.py`；修改后无需改源码。

