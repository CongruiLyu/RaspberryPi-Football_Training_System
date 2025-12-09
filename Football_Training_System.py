# -*- coding: utf-8 -*-
"""
足球运动员训练系统
"""
import RPi.GPIO as GPIO
import cv2
import time
import threading
import tkinter as tk
from tkinter import messagebox
import os
import sys
import numpy as np
from datetime import datetime, timedelta
import json

try:
    import urllib.request
    import urllib.parse
except ImportError:
    urllib = None

sys.path.append(os.path.join(os.path.dirname(__file__), 'EXP_LED'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'PWM-Buzzer'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'Opencv_recognition', 'opencv-recognition'))

from PWM_RGB import RGBLightControl
from PWM_Buzzer import PassiveBuzzerPlayer
from pin_dic import pin_dic
import config


class FootballTrainingSystem:
    def __init__(self):
        GPIO.setmode(GPIO.BOARD)
        self.setup_pins()
        self.system_running = True
        self.training_active = False
        self.face_recognized = False
        self.face_recognition_completed = False
        self.recognized_player_name = None
        self.training_start_time = None
        self.goal_count = 0
        self.last_training_data = {
            'player_name': None,
            'goals': 0,
            'playTime': 0,
            'training_duration': '00:00:00',
            'completed': False
        }
        self.last_reed_trigger_time = None
        self.reed_cooldown_time = config.REED_COOLDOWN_TIME
        self.current_distance = 0
        self.previous_distance = 0
        self.shooting_distances = []
        self.distance_change_threshold = config.DISTANCE_CHANGE_THRESHOLD
        self.stable_threshold = config.STABLE_THRESHOLD
        self.stable_required_count = config.STABLE_REQUIRED_COUNT
        self.shooting_cooldown_count = config.SHOOTING_COOLDOWN_COUNT
        self.is_distance_stable = True
        self.shooting_detected = False
        self.cooldown_count = 0
        self.stable_count = 0
        self.potential_shot_distance = None
        self.potential_shot_count = 0
        self.shot_verification_required = 1
        self.large_change_threshold = config.LARGE_CHANGE_THRESHOLD
        self.initialization_stable_count = 0
        self.initialization_stable_required = config.INITIALIZATION_STABLE_REQUIRED
        self.system_initialized = False
        self.initialization_start_time = None
        self.distance_buffer = []
        self.buffer_size = config.DISTANCE_BUFFER_SIZE
        self.setup_face_recognition()
        self.setup_hardware()
        self.setup_gui()
        self.start_system()
        print("足球训练系统初始化完成！")

    def on_window_close(self):
        if messagebox.askokcancel("确认退出", "确定要关闭系统吗？\n只有通过'停止系统'按钮才能安全关闭系统。"):
            self.stop_system()
            self.root.destroy()
        else:
            pass
    
    def setup_pins(self):
        self.switch_pin = pin_dic['BUTTON_PIN']
        self.ultrasonic_trig = pin_dic['TRIG_PIN']
        self.ultrasonic_echo = pin_dic['ECHO_PIN']
        self.reed_pin = pin_dic['REED_PIN']
        self.rgb_red = pin_dic['LED_R']    
        self.rgb_green = pin_dic['LED_G']  
        self.rgb_blue = pin_dic['LED_B']   
        self.buzzer_pin = pin_dic['BUZZER_PIN']
    
    def setup_face_recognition(self):
        try:
            cascade_path = config.FACE_CASCADE_PATH
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            if self.face_cascade.empty():
                print(f"错误：人脸检测器文件未找到: {cascade_path}")
                self.face_cascade = None
                return 
            model_path = config.FACE_MODEL_PATH
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
            self.recognizer.read(model_path)
            self.face_dict = self.load_face_dictionary()
            self.cap = cv2.VideoCapture(config.CAMERA_INDEX)
            if not self.cap.isOpened():
                print("错误：无法打开摄像头")
                print("请检查：摄像头是否连接 ")
                self.cap = None
                return 
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
            print("人脸识别模块初始化成功")
            print(f"人脸字典: {self.face_dict}")
        except Exception as e:
            print(f"人脸识别初始化失败: {e}")
            self.face_cascade = None
            self.recognizer = None
            self.cap = None
    
    def load_face_dictionary(self):
        face_dict = {}
        try:
            with open(config.FACE_LIST_PATH, 'r', encoding='utf-8') as f:
                for line in f:  
                    parts = line.strip().split() 
                    if len(parts) == 2:  
                        face_dict[int(parts[0])] = parts[1]  
        except Exception as e:
            print(f"加载人脸字典失败: {e}")
        return face_dict 
    
    def setup_hardware(self):
        try:
            GPIO.setup(self.switch_pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
            GPIO.setup(self.ultrasonic_trig, GPIO.OUT)
            GPIO.setup(self.ultrasonic_echo, GPIO.IN)
            GPIO.setup(self.reed_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            GPIO.add_event_detect(self.switch_pin, GPIO.RISING, 
                                callback=self.switch_callback, bouncetime=500)
            GPIO.add_event_detect(self.reed_pin, GPIO.FALLING, 
                                callback=self.goal_callback, bouncetime=200)
            self.rgb_controller = RGBLightControl(
                self.rgb_red,    
                self.rgb_green,  
                self.rgb_blue    
            )
            self.buzzer = PassiveBuzzerPlayer(self.buzzer_pin, 0.3)
            self.buzzer.buzzer_pwm.ChangeDutyCycle(0)
            print("硬件初始化成功")
        except Exception as e:
            print(f"硬件初始化失败: {e}")
            raise  
    
    def setup_gui(self):
        self.root = tk.Tk()
        self.root.title("足球训练系统")
        self.root.geometry("800x600")
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)
        main_frame = tk.Frame(self.root)
        main_frame.pack(expand=True, fill='both', padx=20, pady=20)
        title_label = tk.Label(main_frame, text="足球运动员训练系统", 
                              font=("Arial", 20, "bold"))
        title_label.pack(pady=10)
        self.status_frame = tk.Frame(main_frame)
        self.status_frame.pack(fill='x', pady=10)
        self.status_label = tk.Label(self.status_frame, text="系统状态: 正在识别人脸...", 
                                 font=("Arial", 14), fg="orange")
        self.status_label.pack()
        self.face_status_label = tk.Label(self.status_frame, text="人脸识别: 识别中...", 
                                        font=("Arial", 12), fg="orange")
        self.face_status_label.pack()
        info_frame = tk.Frame(main_frame)
        info_frame.pack(fill='x', pady=10)
        self.distance_label = tk.Label(info_frame, text="射门距离: -- 米", 
                                     font=("Arial", 12))
        self.distance_label.pack()
        self.all_distances_label = tk.Label(info_frame, text="所有射门距离: 无", 
                                           font=("Arial", 10), fg="gray")
        self.all_distances_label.pack()
        self.goal_label = tk.Label(info_frame, text="进球数: 0", 
                                  font=("Arial", 12))
        self.goal_label.pack()
        self.time_label = tk.Label(info_frame, text="训练时间: 00:00:00", 
                                  font=("Arial", 12))
        self.time_label.pack()
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=20)
        self.stop_button = tk.Button(button_frame, text="结束训练", 
                                   command=lambda: self.stop_training(from_button=True),
                                   font=("Arial", 14), bg="red", fg="white")
        self.stop_button.pack(side='left', padx=10)
        self.system_stop_button = tk.Button(button_frame, text="停止系统", 
                                           command=self.stop_system,
                                           font=("Arial", 14), bg="gray", fg="white")
        self.system_stop_button.pack(side='left', padx=10)
        log_frame = tk.Frame(main_frame)
        log_frame.pack(fill='both', expand=True, pady=10)
        tk.Label(log_frame, text="训练日志:", font=("Arial", 12, "bold")).pack(anchor='w')
        self.log_text = tk.Text(log_frame, height=10, width=70)
        scrollbar = tk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        self.log_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        self.update_display()

    def switch_callback(self, pin):
        if not self.system_running:  
            self.start_system()
        elif self.training_active:  
            self.stop_training()
    
    def goal_callback(self, pin):
        if self.training_active:
            current_time = time.time()  
            if self.last_reed_trigger_time is not None:
                time_interval = current_time - self.last_reed_trigger_time
                if time_interval < self.reed_cooldown_time:
                    self.last_reed_trigger_time = current_time
                    return  
            self.goal_count += 1
            self.log_message(f"进球！总进球数: {self.goal_count}")
            self.last_reed_trigger_time = current_time
            self.blink_green_led()
            self.play_goal_sound()
    
    def start_system(self):
        self.system_running = True
        self.log_message("系统启动，开始人脸识别...")
        self.status_label.config(text="系统状态: 正在识别人脸...", fg="orange")
        print(f"摄像头状态: {self.cap is not None}")
        print(f"人脸检测器状态: {self.face_cascade is not None}")
        print(f"人脸识别器状态: {self.recognizer is not None}")
        print(f"人脸字典: {self.face_dict}")
        threading.Thread(target=self.face_recognition_loop, daemon=True).start()
    
    def stop_system(self):
        if not messagebox.askokcancel("确认停止", "确定要停止整个系统吗？"):
            return  
        self.system_running = False
        self.training_active = False
        self.face_recognized = False
        self.face_recognition_completed = False
        self.log_message("系统已停止")
        self.status_label.config(text="系统状态: 已停止", fg="red")
        self.face_status_label.config(text="人脸识别: 已停止", fg="red")
        self.rgb_controller.update_color((0, 0, 0))
        self.root.quit()
        self.root.destroy()
    
    def face_recognition_loop(self):
        print("开始人脸识别循环...")
        if not self.cap:
            self.log_message("摄像头未初始化")
            print("摄像头未初始化")
            return
        if not self.face_cascade:
            self.log_message("人脸检测器未初始化")
            print("人脸检测器未初始化")
            return
        if not self.recognizer:
            self.log_message("人脸识别器未初始化")
            print("人脸识别器未初始化")
            return
        print("人脸识别循环开始运行...")
        self.log_message("人脸识别循环开始运行...")
        while self.system_running and not self.face_recognition_completed:
            ret, frame = self.cap.read()
            if not ret:
                print("无法读取摄像头画面")
                continue
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.1, 5)
            cv2.putText(frame, "Face Recognition - Press 'q' to quit", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            if len(faces) == 0:
                cv2.putText(frame, "No Face Detected", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                cv2.putText(frame, f"Faces Detected: {len(faces)}", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                if self.recognizer and self.face_dict:
                    id_face, confidence = self.recognizer.predict(gray[y:y+h, x:x+w])
                    cv2.putText(frame, f"ID: {id_face}, Conf: {confidence:.2f}", 
                               (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                    if confidence < config.FACE_CONFIDENCE_THRESHOLD and id_face in self.face_dict:
                        player_name = self.face_dict[id_face]
                        self.face_recognized = True
                        self.face_recognition_completed = True
                        cv2.putText(frame, f"Recognized: {player_name}", 
                                   (x, y+h+20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                        self.log_message(f"人脸识别成功: {player_name}")
                        self.face_status_label.config(text=f"人脸识别: {player_name}", fg="green")
                        self.recognized_player_name = player_name
                        cv2.imshow('Face Recognition', frame)
                        cv2.waitKey(1000)  
                        self.start_training()
                        threading.Thread(target=self.distance_measurement_loop, daemon=True).start()
                        cv2.destroyAllWindows()
                        self.log_message("进入训练模式，摄像头已关闭")
                        return
                    else:
                        cv2.putText(frame, "Unknown Person", 
                                   (x, y+h+20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.imshow('Face Recognition', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        cv2.destroyAllWindows()
        print("人脸识别循环结束")
    
    def show_face_recognition_error(self):
        messagebox.showerror("人脸识别失败", 
                           "人脸识别失败，请联系管理员重新录入信息")
    
    def distance_measurement_loop(self):
        while self.system_running:
            try:
                if not self.training_active or not self.face_recognized:
                    time.sleep(0.5)
                    continue
                
                raw_distance = self.measure_distance()
                if raw_distance > 0:
                    distance = self.filter_distance(raw_distance)
                    self.current_distance = distance
                else:
                    if hasattr(self, '_last_error_log_time'):
                        if time.time() - self._last_error_log_time > 5:
                            self.log_message(f"警告: 超声波测距失败 (raw_distance={raw_distance:.3f})")
                            self._last_error_log_time = time.time()
                    else:
                        self._last_error_log_time = time.time()
                        self.log_message(f"警告: 超声波测距失败，开始记录错误日志")
                    if self.previous_distance > 0:
                        self.previous_distance = 0
                        self.stable_count = 0
                        self.distance_buffer = []
                    if self.cooldown_count > 0:
                        self.cooldown_count -= 1
                        if self.cooldown_count == 0 and self.shooting_detected:
                            self.shooting_detected = False
                            self.is_distance_stable = True
                            self.potential_shot_distance = None
                            self.potential_shot_count = 0
                    time.sleep(0.5)
                    continue
                if self.previous_distance > 0:
                    distance_change = distance - self.previous_distance  
                    if distance_change < -self.distance_change_threshold:
                        if self.system_initialized and self.is_distance_stable and not self.shooting_detected and self.cooldown_count == 0:
                            if abs(distance_change) >= self.large_change_threshold:
                                shooting_distance = self.previous_distance
                                self.shooting_distances.append(shooting_distance)
                                self.log_message(f"检测到射门！射门距离: {shooting_distance:.2f} 米 (第{len(self.shooting_distances)}次)")
                                self.update_shooting_distance_display()
                                self.is_distance_stable = False
                                self.shooting_detected = True
                                self.cooldown_count = self.shooting_cooldown_count
                                self.stable_count = 0
                                self.potential_shot_distance = None
                                self.potential_shot_count = 0
                            else:
                                if self.potential_shot_distance is None:
                                    self.potential_shot_distance = self.previous_distance
                                    self.potential_shot_count = 1
                                else:
                                    self.potential_shot_count += 1
                                    if self.potential_shot_count >= self.shot_verification_required:
                                        shooting_distance = self.potential_shot_distance
                                        self.shooting_distances.append(shooting_distance)
                                        self.log_message(f"检测到射门！射门距离: {shooting_distance:.2f} 米 (第{len(self.shooting_distances)}次)")
                                        self.update_shooting_distance_display()
                                        self.is_distance_stable = False
                                        self.shooting_detected = True
                                        self.cooldown_count = self.shooting_cooldown_count
                                        self.stable_count = 0
                                        self.potential_shot_distance = None
                                        self.potential_shot_count = 0
                        else:
                            self.potential_shot_distance = None
                            self.potential_shot_count = 0
                    elif abs(distance_change) <= self.stable_threshold:
                        if self.potential_shot_distance is not None:
                            self.potential_shot_distance = None
                            self.potential_shot_count = 0
                        self.stable_count += 1
                        if not self.system_initialized:
                            if self.initialization_start_time is None:
                                self.initialization_start_time = time.time()
                            self.initialization_stable_count += 1
                            elapsed_time = time.time() - self.initialization_start_time
                            if self.initialization_stable_count >= self.initialization_stable_required or elapsed_time >= 5.0:
                                self.system_initialized = True
                                self.log_message(f"系统初始化完成，开始检测射门 (稳定{self.initialization_stable_count}次，用时{elapsed_time:.1f}秒)")
                        if self.stable_count >= self.stable_required_count:
                            self.is_distance_stable = True
                            if self.shooting_detected and self.cooldown_count == 0:
                                self.shooting_detected = False
                                self.log_message("距离稳定，准备检测下一次射门...")
                            self.stable_count = 0
                    else:
                        self.stable_count = 0
                        if not self.system_initialized:
                            if abs(distance_change) > self.stable_threshold * 1.5:
                                self.initialization_stable_count = 0
                        if distance_change > self.stable_threshold:
                            if self.shooting_detected and self.cooldown_count == 0:
                                self.shooting_detected = False
                                self.is_distance_stable = True
                        elif distance_change < 0 and distance_change > -self.distance_change_threshold:
                            if self.shooting_detected and self.cooldown_count == 0:
                                self.shooting_detected = False
                    self.previous_distance = distance
                else:
                    if self.previous_distance == 0:
                        self.previous_distance = distance
                        self.log_message(f"初始化距离: {distance:.2f} 米")
                if self.cooldown_count > 0:
                    self.cooldown_count -= 1
                    if self.cooldown_count == 0 and self.shooting_detected:
                        self.shooting_detected = False
                        self.is_distance_stable = True
                        self.potential_shot_distance = None
                        self.potential_shot_count = 0
                        self.log_message("冷却期结束，准备检测下一次射门...")
                time.sleep(0.5)
            except Exception as e:
                self.log_message(f"距离测量循环错误: {e}")
                print(f"距离测量循环错误: {e}")
                import traceback
                traceback.print_exc()
                time.sleep(1)
                continue
        print("距离测量循环退出")
    
    def update_shooting_distance_display(self):
        if self.shooting_distances:
            latest_distance = self.shooting_distances[-1]
            self.distance_label.config(text=f"射门距离: {latest_distance:.2f} 米")
            distances_text = ", ".join([f"{d:.2f}" for d in self.shooting_distances])
            self.all_distances_label.config(text=f"所有射门距离: {distances_text} 米")
        else:
            self.distance_label.config(text="射门距离: -- 米")
            self.all_distances_label.config(text="所有射门距离: 无")
    
    def measure_distance(self):
        try:
            GPIO.output(self.ultrasonic_trig, GPIO.LOW)
            time.sleep(0.00001)
            GPIO.output(self.ultrasonic_trig, GPIO.HIGH)
            time.sleep(0.00001)
            GPIO.output(self.ultrasonic_trig, GPIO.LOW)
            timeout_start = time.time()
            timeout = 0.03
            while GPIO.input(self.ultrasonic_echo) == GPIO.LOW:
                if time.time() - timeout_start > timeout:
                    return 0
            start_time = time.time()
            timeout_start = time.time()
            while GPIO.input(self.ultrasonic_echo) == GPIO.HIGH:
                if time.time() - timeout_start > timeout:
                    return 0
            end_time = time.time()
            duration = end_time - start_time
            if duration <= 0:
                return 0
            distance = (duration * 340) / 2
            if distance < 0.02 or distance > 3:
                return 0
            return distance
        except Exception as e:
            if not hasattr(self, '_measure_error_logged'):
                self.log_message(f"距离测量错误: {e}")
                self._measure_error_logged = True
            return 0
    
    def filter_distance(self, distance):
        if distance <= 0:
            return 0
        self.distance_buffer.append(distance)
        if len(self.distance_buffer) > self.buffer_size:
            self.distance_buffer.pop(0) 
        if len(self.distance_buffer) < self.buffer_size:
            return distance
        sorted_buffer = sorted(self.distance_buffer)
        median = sorted_buffer[len(sorted_buffer) // 2]
        return median
    
    def start_training(self):
        if self.training_active:
            return  
        self.training_active = True
        self.training_start_time = datetime.now()
        self.goal_count = 0
        self.last_reed_trigger_time = None
        self.shooting_distances = []
        self.previous_distance = 0
        self.is_distance_stable = True
        self.shooting_detected = False
        self.cooldown_count = 0
        self.stable_count = 0
        self.potential_shot_distance = None
        self.potential_shot_count = 0
        self.potential_shot_count = 0
        self.initialization_stable_count = 0
        self.system_initialized = False
        self.initialization_start_time = None
        self.distance_buffer = []
        self.update_shooting_distance_display()
        self.log_message("训练开始！")
        self.status_label.config(text="系统状态: 训练中", fg="blue")
        self.rgb_controller.update_color((0, 0, 255))
    
    def sync_training_data_to_web(self, player_name, goals, play_time):
        try:
            data = {
                'player_name': player_name,
                'goals': goals,
                'playTime': play_time,
                'period': 'daily'  
            }
            json_data = json.dumps(data).encode('utf-8')
            url = 'http://localhost:5000/api/save-training-data'
            req = urllib.request.Request(
                url,
                data=json_data,
                headers={'Content-Type': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                result = json.loads(response.read().decode('utf-8'))
                if result.get('success'):
                    self.log_message(f"训练数据已同步到Web: {player_name}, {goals}球, {play_time}秒")
                    return True
                else:
                    self.log_message(f"数据同步失败: {result.get('error', '未知错误')}")
                    return False
        except urllib.error.URLError as e:
            self.log_message(f"Web服务器连接失败，数据未同步: {e}")
            return False
        except Exception as e:
            self.log_message(f"同步数据时出错: {e}")
            return False
    
    def stop_training(self, from_button=False):
        if not self.training_active:
            return
        if from_button:
            if not messagebox.askokcancel("确认结束训练", "确定要结束当前训练吗？"):
                return  
        self.training_active = False
        training_duration = datetime.now() - self.training_start_time
        training_duration_seconds = int(training_duration.total_seconds())
        self.last_training_data = {
            'player_name': self.recognized_player_name,
            'goals': self.goal_count,
            'playTime': training_duration_seconds,
            'training_duration': str(training_duration).split('.')[0],
            'completed': True
        }
        if self.recognized_player_name and (self.goal_count > 0 or training_duration_seconds > 0):
            threading.Thread(
                target=self.sync_training_data_to_web,
                args=(self.recognized_player_name, self.goal_count, training_duration_seconds),
                daemon=True
            ).start()
        if self.shooting_distances:
            distances_str = ", ".join([f"{d:.2f}" for d in self.shooting_distances])
            distances_info = f"{distances_str} 米 (共{len(self.shooting_distances)}次射门)"
        else:
            distances_info = "无射门记录"
        
        stats = f"""
训练结束！
训练时间: {str(training_duration).split('.')[0]}
进球数量: {self.goal_count}
射门距离: {distances_info}
        """
        self.log_message(stats)
        if from_button:
            messagebox.showinfo("训练完成", stats)
        self.rgb_controller.update_color((0, 0, 0))
        self.status_label.config(text="系统状态: 等待下一次训练", fg="orange")
        self.face_status_label.config(text=f"人脸识别: {self.recognized_player_name}", fg="green")
    
    def blink_green_led(self):
        def blink():
            for _ in range(3):
                self.rgb_controller.update_color((0, 255, 0))
                time.sleep(0.2)
                self.rgb_controller.update_color((0, 0, 0))
                time.sleep(0.2)
            if self.training_active:
                self.rgb_controller.update_color((0, 0, 255))
        threading.Thread(target=blink, daemon=True).start()
    
    def play_goal_sound(self):
        def play_sound():
            self.buzzer.buzzer_pwm.ChangeDutyCycle(50)
            self.buzzer.buzzer_pwm.ChangeFrequency(800)
            time.sleep(0.5)
            self.buzzer.buzzer_pwm.ChangeDutyCycle(0)
        threading.Thread(target=play_sound, daemon=True).start()
    
    def log_message(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        print(log_entry.strip())

    def update_display(self):
        if self.training_active and self.training_start_time:
            elapsed = datetime.now() - self.training_start_time
            time_str = str(elapsed).split('.')[0]
            self.time_label.config(text=f"训练时间: {time_str}")
        self.goal_label.config(text=f"进球数: {self.goal_count}")
        self.root.after(100, self.update_display)
    
    def cleanup(self):
        print("正在清理系统资源...")
        self.system_running = False
        self.training_active = False
        self.face_recognition_completed = False        
        time.sleep(0.5)
        try:
            if hasattr(self, 'cap') and self.cap:
                self.cap.release()
        except:
            pass
        
        try:
            cv2.destroyAllWindows()
        except:
            pass
        try:
            if hasattr(self, 'rgb_controller'):
                self.rgb_controller.update_color((0, 0, 0))
        except:
            pass
        try:
            if hasattr(self, 'buzzer') and self.buzzer:
                self.buzzer.buzzer_pwm.ChangeDutyCycle(0)
                self.buzzer.buzzer_pwm.stop()
        except:
            pass
        try:
            GPIO.cleanup()
        except:
            pass
        print("系统资源已清理")
    
    def run(self):
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("系统被用户中断")
        finally:
            self.cleanup()

def main():
    try:
        system = FootballTrainingSystem()
        try:
            from web_app import app, set_training_system
            set_training_system(system)
            flask_thread = threading.Thread(
                target=lambda: app.run(host=config.WEB_HOST, port=config.WEB_PORT, debug=config.DEBUG_MODE, use_reloader=False),
                daemon=True
            )
            flask_thread.start()
            print(f"Web服务器已启动: http://{config.WEB_HOST}:{config.WEB_PORT}")
            print(f"    本地访问: http://localhost:{config.WEB_PORT}")
            print(f"    网络访问: http://<树莓派IP>:{config.WEB_PORT}")
        except ImportError:
            print("警告: Flask未安装，Web服务器未启动。")
            print("      如果需要Web功能，请运行: pip install Flask")
        except Exception as e:
            print(f"Web服务器启动失败: {e}")
            print("      主程序将继续运行，但Web功能不可用")
        system.run()
    except Exception as e:
        print(f"系统运行错误: {e}")
        import traceback
        traceback.print_exc()  
    finally:
        GPIO.cleanup()
        print("程序已退出")

if __name__ == "__main__":
    main()
