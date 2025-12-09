# -*- coding: utf-8 -*-

import cv2
import os

if __name__ == "__main__":
    str_face_id = ""
    index_photo = 0
    # 数据集保存根目录（按你的需求指定）
    dataset_root = "/home/pi/Code/Opencv_recognition/face-collect/datas/"
    
    # 确保根目录存在
    if not os.path.exists(dataset_root):
        os.makedirs(dataset_root)
        print(f"? 已创建数据集根目录：{dataset_root}")

    # 加载人脸检测器（确保文件路径正确，若报错需补全完整路径）
    face_cascade_path = "haarcascade_frontalface_alt.xml"
    # 若上面路径报错，替换为完整路径（示例）：
    # face_cascade_path = "/home/pi/Code/Opencv_recognition/face-collect/haarcascade_frontalface_alt.xml"
    faceCascade = cv2.CascadeClassifier(face_cascade_path)
    
    if faceCascade.empty():
        print(f"? 错误：未找到人脸检测器文件，请检查路径是否正确 -> {face_cascade_path}")
        exit(1)

    # 打开摄像头（树莓派可能需要用0或1，若黑屏尝试换为1）
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("? 错误：无法打开摄像头！请检查摄像头连接或尝试更换VideoCapture(1)")
        exit(1)

    # 关键提示：提醒用户激活窗口
    print("\n?? 重要提示：")
    print("1. 请点击弹出的'FACE'摄像头窗口（激活焦点）")
    print("2. 按 'c' 键：拍摄并保存人脸图片")
    print("3. 按 'x' 键：切换到下一个人（清空当前ID）")
    print("4. 按 'q' 键：退出程序\n")

    while True:
        # 1. 处理人脸ID（空则创建新ID和文件夹）
        if str_face_id.strip() == "":
            # 输入ID时，确保终端有焦点（此时按回车生效）
            print("?? 请在终端输入新的人脸ID（如'panhui'），然后按回车：")
            str_face_id = input()  # 单独一行输入，避免与窗口焦点冲突
            index_photo = 0
            
            # 创建个人数据集文件夹
            person_dir = os.path.join(dataset_root, str_face_id)
            if not os.path.exists(person_dir):
                os.makedirs(person_dir)
                print(f"? 已为ID '{str_face_id}' 创建文件夹：{person_dir}")
            else:
                print(f"?? ID '{str_face_id}' 的文件夹已存在，将继续保存图片")
          
        # 2. 读取摄像头画面
        success, img = cap.read()
        if not success:
            print("?? 警告：无法读取摄像头画面，跳过当前帧")
            continue
        
        # 3. 人脸检测与画框
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = faceCascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(50, 50),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        # 检测到人脸时画蓝色框，未检测到则提示
        if len(faces) == 0:
            # 在画面上显示“未检测到人脸”提示
            cv2.putText(img, "No Face Detected", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        else:
            for (x, y, w, h) in faces:
                cv2.rectangle(img, (x, y), (x+w, y+h), (255, 0, 0), 3)
                # 在框旁显示当前ID和已拍数量
                cv2.putText(img, f"ID: {str_face_id} | Count: {index_photo}", 
                            (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        # 4. 显示画面（必须确保窗口正常弹出）
        cv2.imshow("FACE", img)
        
        # 5. 按键处理（核心：确保窗口有焦点时才能捕获按键）
        key = cv2.waitKey(1) & 0xFF
          
        # 按 'c' 键保存图片（需摄像头窗口有焦点）
        if key == ord('c'):
            if len(faces) == 0:
                print("?? 未检测到人脸，无法保存图片，请调整角度！")
                continue
            # 保存当前检测到的所有人脸（通常是1张）
            person_dir = os.path.join(dataset_root, str_face_id)
            for (x, y, w, h) in faces:
                roi = img[y:y+h, x:x+w]  # 截取人脸区域
                save_path = os.path.join(person_dir, f"{index_photo}.jpg")
                cv2.imwrite(save_path, roi)
                print(f"?? 已保存图片：{save_path}")
                index_photo += 1
            key = 0  # 重置按键，避免连续触发
        
        # 按 'x' 键切换下一个人（需摄像头窗口有焦点）
        elif key == ord('x'):
            print(f"\n?? 已切换ID：当前ID '{str_face_id}' 已清空")
            str_face_id = ""
            key = 0
        
        # 按 'q' 键退出（需摄像头窗口有焦点）
        elif key == ord('q'):
            print("\n?? 程序正常退出")
            break
    
    # 释放资源（必须执行，避免摄像头占用）
    cap.release()
    cv2.destroyAllWindows()