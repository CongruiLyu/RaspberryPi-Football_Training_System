import RPi.GPIO as GPIO
import time
from pin_dic import pin_dic

class RGBLightControl:
    def __init__(self, red_pin, green_pin, blue_pin):
        self.led_pins = [red_pin, green_pin, blue_pin]
        
        # 配置引脚为输出并初始化为低电平（关闭LED）
        for led_pin in self.led_pins:
            GPIO.setup(led_pin, GPIO.OUT)
            GPIO.output(led_pin, GPIO.LOW)
        
        # 初始化PWM组件，设定频率为2000Hz
        self.pwm_red = GPIO.PWM(red_pin, 2000)
        self.pwm_green = GPIO.PWM(green_pin, 2000)
        self.pwm_blue = GPIO.PWM(blue_pin, 2000)
        
        # 启动PWM，初始占空比设为0
        self.pwm_red.start(0)
        self.pwm_green.start(0)
        self.pwm_blue.start(0)
    
    def convert_color_range(self, color_value, orig_min=0, orig_max=255, target_min=0, target_max=100):
        """将0-255的颜色值转换为0-100的PWM占空比"""
        return (color_value - orig_min) * (target_max - target_min) / (orig_max - orig_min) + target_min
    
    def update_color(self, rgb_values):
        """更新LED显示的颜色，接收(R, G, B)格式的元组"""
        red, green, blue = rgb_values
        
        # 计算各颜色对应的占空比
        red_duty = self.convert_color_range(red)
        green_duty = self.convert_color_range(green)
        blue_duty = self.convert_color_range(blue)
        
        # 应用计算得到的占空比
        self.pwm_red.ChangeDutyCycle(red_duty)
        self.pwm_green.ChangeDutyCycle(green_duty)
        self.pwm_blue.ChangeDutyCycle(blue_duty)
    
    def shut_down(self):
        """停止PWM输出并释放GPIO资源"""
        self.pwm_red.stop()
        self.pwm_green.stop()
        self.pwm_blue.stop()
        for pin in self.led_pins:
            GPIO.output(pin, GPIO.HIGH)
        GPIO.cleanup()

if __name__ == "__main__":
    # 配置GPIO引脚编号模式
    GPIO.setmode(GPIO.BOARD)
    
    # 从引脚字典获取RGB对应的引脚
    red_led_pin = pin_dic['G17']
    green_led_pin = pin_dic['G16']
    blue_led_pin = pin_dic['G13']
    
    # 创建RGB灯控制器实例
    rgb_controller = RGBLightControl(red_led_pin, green_led_pin, blue_led_pin)
    
    # 定义需要循环显示的颜色列表
    color_list = [
        (255, 0, 0),    # 红色
        (0, 255, 0),    # 绿色
        (0, 0, 255),    # 蓝色
        (255, 255, 0),  # 黄色
        (0, 197, 204),  # 青色
        (192, 255, 62), # 浅绿色
        (148, 0, 211),  # 紫色
        (118, 238, 0)   # 亮绿色
    ]
    
    try:
        # 循环展示颜色序列
        while True:
            for current_color in color_list:
                print(current_color)
                rgb_controller.update_color(current_color)
                time.sleep(3)
    except KeyboardInterrupt:
        print('\n用户通过Ctrl+C终止程序')
    finally:
        rgb_controller.shut_down()