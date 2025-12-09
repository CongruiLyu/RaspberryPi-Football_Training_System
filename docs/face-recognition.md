# 人脸采集与识别流程

## 采集人脸数据
```bash
cd Opencv_recognition/face-collect
python face_collect_new.py
```
- 输入球员 ID（如 `zhangtaiwen`）。
- 摄像头窗口按 `c` 拍照（建议每人≥3-5 张）。
- 按 `x` 切换下一位，`q` 退出。
- 照片保存在 `face-collect/datas/<id>/` 下。

## 训练人脸识别模型
```bash
cd Opencv_recognition/opencv-recognition
python train_model_LBP.py
```
模型输出到 `opencv-recognition/models/trainer.yml`。

## 配置人脸字典
编辑 `Opencv_recognition/opencv-recognition/face_list.txt`：
```
0 lishanshan
1 panhui
2 zhangtaiwen
```
格式：`ID 姓名`（与采集/训练使用的 ID 对应）。

## 运行识别
- 完整系统：`python Football_Training_System.py`
- Web 模式：`python web_app.py --headless`

## 路径来源
所有文件路径在 `config.py` 中集中配置：
- `FACE_CASCADE_PATH` 人脸检测器
- `FACE_MODEL_PATH`   模型
- `FACE_LIST_PATH`    字典文件
- `FACE_DATA_DIR`     数据集目录

