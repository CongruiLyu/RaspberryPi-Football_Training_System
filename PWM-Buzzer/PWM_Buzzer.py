import RPi.GPIO as GPIO
import time
from pin_dic import pin_dic


class PassiveBuzzerPlayer(object):
    def __init__(self, buzzer_pin, beat_duration):
        # 设置蜂鸣器引脚模式（此处统一设置一次即可）
        GPIO.setmode(GPIO.BOARD)  # 移到初始化方法中，避免外部重复设置
        self.buzzer_pin = buzzer_pin
        GPIO.setup(self.buzzer_pin, GPIO.OUT)

        # 创建PWM对象，初始频率 440 Hz，占空比 50%
        self.buzzer_pwm = GPIO.PWM(buzzer_pin, 440)
        self.buzzer_pwm.start(50)
        
        # 音符到频率的映射 
        self.freq_map = {
            "cl1": 131, "cl2": 147, "cl3": 165, "cl4": 175, "cl5": 196, "cl6": 220, "cl7": 247,
            "cm1": 262, "cm2": 294, "cm3": 330, "cm4": 350, "cm5": 392, "cm6": 440, "cm7": 494,
            "ch1": 523, "ch2": 587, "ch3": 659, "ch4": 698, "ch5": 784, "ch6": 880, "ch7": 988,
            "R": 0  # 休息时频率设为0（静音）
        }
        self.beat_duration = beat_duration
        
    def play_tune(self, notes_list, durations_list):
        for note, duration in zip(notes_list, durations_list):  # for循环体需要缩进
            frequency = self.freq_map.get(note, 0)  # 找不到音符默认为0（静音）

            if frequency > 0:
                self.buzzer_pwm.ChangeFrequency(frequency)  # 缩进对齐
            else:
                self.buzzer_pwm.ChangeFrequency(0)  # 明确处理休息（静音）
                
            # 保持蜂鸣时间
            time.sleep(self.beat_duration * duration)
            
            # 音符间短暂静音，避免粘连
            self.buzzer_pwm.ChangeFrequency(0)
            time.sleep(0.01) 
    
    def cleanup_gpio(self):
        """停止PWM并清理GPIO资源"""
        self.buzzer_pwm.stop()
        GPIO.output(self.buzzer_pin, GPIO.LOW)
        GPIO.cleanup()
        

if __name__ == "__main__":
    # 定义buzzer引脚（从pin_dic获取，默认11）
    buzzer_gpio_pin = pin_dic.get('G17', 11) 
    
    # 创建播放器实例，设置节拍时长（0.4秒）
    player = PassiveBuzzerPlayer(buzzer_gpio_pin) 

    # 《小星星》音符和节拍
    melody_notes = [
        'cm1', 'cm1', 'cm5', 'cm5', 
        'cm6', 'cm6', 'cm5', 'R', 
        'cm4', 'cm4', 'cm3', 'cm3', 
        'cm2', 'cm2', 'cm1', 'R'
    ]
    
    melody_beats = [
        1, 1, 1, 1, 
        1, 1, 2, 1,
        1, 1, 1, 1,
        1, 1, 2, 1
    ]
    
    # 循环演奏
    try:
        while True:
            player.play_tune(melody_notes, melody_beats)
            time.sleep(1)  # 每轮间隔1秒
    except KeyboardInterrupt:
        print('\n接收到中断信号，退出程序。')    
    finally:
        player.cleanup_gpio()