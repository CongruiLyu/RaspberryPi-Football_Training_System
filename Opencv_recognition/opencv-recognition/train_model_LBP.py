import cv2
import os
import numpy as np

# 获取所有人脸ID文件夹（一级子文件夹）
def get_face_list(path):
    if not os.path.exists(path):
        print(f"错误：路径不存在 - {path}")
        return []
    dirs = []
    for name in os.listdir(path):
        sub_path = os.path.join(path, name)
        if os.path.isdir(sub_path):  # 仅保留文件夹
            dirs.append(name)
    return dirs

if __name__ == "__main__":
    # 创建人脸识别器
    recognizer = cv2.face.LBPHFaceRecognizer_create()

    # 人脸ID映射字典
    dic_face = {}

    # 修正为正确的数据集路径
    base_path = "/home/pi/Code_new/Opencv_recognition/face-collect/datas/"
    print(f"使用的数据集路径：{base_path}")  # 确认路径是否正确

    # 获取所有人脸ID文件夹
    face_ids = get_face_list(base_path)
    # 对文件夹列表进行排序，确保一致的顺序
    face_ids = sorted(face_ids)
    print(f"检测到的人脸文件夹数量：{len(face_ids)}")
    print(f"文件夹列表：{face_ids}")  # 此处应显示6个文件夹名称

    # 存储人脸数据和对应的ID
    faceSamples = []
    ids = []

    # 遍历每个文件夹
    for i, face_id in enumerate(face_ids):
        dic_face[i] = face_id
        path_img_face = os.path.join(base_path, face_id)
        print(f"\n处理文件夹：{face_id}（路径：{path_img_face}）")

        # 统计当前文件夹的有效图片数量
        valid_img_count = 0

        # 遍历文件夹内的所有文件
        for face_img in os.listdir(path_img_face):
            # 支持多种图片格式（忽略大小写）
            if face_img.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                file_face_img = os.path.join(path_img_face, face_img)
                
                # 读取图片并检查是否成功
                img = cv2.imread(file_face_img)
                if img is None:
                    print(f"⚠️ 跳过无效图片：{file_face_img}（可能损坏或格式不支持）")
                    continue

                # 转换为灰度图
                gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                
                # 添加到训练集
                faceSamples.append(gray_img)
                ids.append(i)
                valid_img_count += 1

        print(f"✅ 文件夹 {face_id} 成功加载 {valid_img_count} 张图片")

    # 检查总样本数
    print(f"\n总训练样本数：{len(faceSamples)}")
    if len(faceSamples) == 0:
        print("错误：未找到任何有效图片，请检查数据集！")
        exit()

    # 训练模型
    recognizer.train(faceSamples, np.array(ids))

    # 保存模型（确保模型保存路径存在）
    model_path = '/home/pi/Code_new/Opencv_recognition/opencv-recognition/models/trainer.yml'
    # 若模型保存路径不存在，创建目录
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    recognizer.save(model_path)
    print(f"\n模型已保存至：{model_path}")

    # 保存人脸ID映射表
    face_list_path = '/home/pi/Code_new/Opencv_recognition/opencv-recognition/face_list.txt'
    with open(face_list_path, 'w', encoding='utf-8') as f:
        for idx, face_id in dic_face.items():
            f.write(f"{idx} {face_id}\n")
    print(f"人脸ID映射表已保存至 {face_list_path}")