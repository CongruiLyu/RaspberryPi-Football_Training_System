import cv2
import os
import numpy as np

# 读取人脸字典（最新版本，无np.loadtxt）
def read_dic_face(file_path):
    dic_face = {}
    try:
        # 打印文件内容排查问题
        with open(file_path, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            print("=== 文件内容详情 ===")
            for i, line in enumerate(all_lines, 1):
                print(f"第{i}行原始内容：{repr(line)}")  # 显示隐藏字符

        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    print(f"跳过空行（第{line_num}行）")
                    continue
                parts = line.split()
                if len(parts) != 2:
                    print(f"第{line_num}行格式错误，拆分后：{parts}（需要2个元素）")
                    continue
                try:
                    face_id = int(parts[0])
                except ValueError:
                    print(f"第{line_num}行ID不是数字：{parts[0]}")
                    continue
                dic_face[face_id] = parts[1]
        print("=== 最终读取的字典 ===")
        print(dic_face)
        return dic_face
    except FileNotFoundError:
        print(f"错误：文件不存在 -> {file_path}")
        return {}
    except Exception as e:
        print(f"读取失败：{str(e)}")
        return {}

if __name__ == "__main__":    
    # 加载人脸字典
    dic_face = read_dic_face("/home/pi/Code_new/Opencv_recognition/opencv-recognition/face_list.txt")
    
    # 加载人脸检测器（确保路径正确）
    faceCascade = cv2.CascadeClassifier(
        '/home/pi/Code_new/Opencv_recognition/face-collect/haarcascade_frontalface_alt.xml'
    )
    if faceCascade.empty():
        print("错误：未找到人脸检测器文件，请检查路径")
        exit(1)
    
    # 加载训练模型
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    try:
        recognizer.read("/home/pi/Code_new/Opencv_recognition/opencv-recognition/models/trainer.yml")
    except Exception as e:
        print(f"错误：加载trainer.yml失败 -> {str(e)}")
        exit(1)
    
    # 打开摄像头
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("错误：无法打开摄像头")
        exit(1)

    while True:
        success, img = cap.read()
        if not success:
            print("警告：无法读取摄像头画面")
            continue
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = faceCascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(50, 50),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        for (x, y, w, h) in faces:
            cv2.rectangle(img, (x, y), (x+w, y+h), (255, 0, 0), 3)
            id_face, confidence = recognizer.predict(gray[y:y+h, x:x+w])
            
            if confidence < 100 and id_face in dic_face:
                str_face = dic_face[id_face]
                str_confidence = f"  {confidence:.2f}"
            else:
                str_face = "unknown"
                str_confidence = f"  {confidence:.2f}"
            
            cv2.putText(
                img, 
                str_face + str_confidence, 
                (x+5, y-5), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                1, 
                (0, 0, 255), 
                2
            )
        
        cv2.imshow("FACE", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
          
    cap.release()
    cv2.destroyAllWindows()