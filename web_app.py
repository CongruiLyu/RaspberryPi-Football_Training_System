#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
足球训练系统Web应用
使用Flask提供Web界面和API接口
"""

from flask import Flask, render_template, jsonify, request
import json
import os
import sys
import threading
from datetime import datetime

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False  # 支持中文JSON

# 全局变量存储训练系统实例（需要在主程序中设置）
training_system = None

def set_training_system(system_instance):
    """设置训练系统实例"""
    global training_system
    training_system = system_instance

def init_training_system(headless=False):
    """初始化训练系统
    
    Args:
        headless: 如果为True，尝试以无GUI模式初始化（仅Web模式）
    """
    global training_system
    
    if training_system is not None:
        print("[OK] 训练系统已初始化")
        return True
    
    try:
        print("正在初始化训练系统...")
        from Football_Training_System import FootballTrainingSystem
        
        if headless:
            # 无GUI模式：只初始化基本功能，不启动GUI
            print("[WARN] 无GUI模式：训练系统将以最小化模式运行")
            print("       注意：某些功能可能需要GUI界面才能正常工作")
        
        # 尝试初始化训练系统
        # 注意：如果硬件不可用，这里可能会抛出异常
        system = FootballTrainingSystem()
        
        # 设置系统为运行状态
        system.system_running = True
        
        if headless:
            # 无GUI模式：启动后台服务线程
            print("启动后台服务（无GUI模式）...")
            
            # 启动人脸识别线程（如果可用）
            try:
                if hasattr(system, 'face_cascade') and hasattr(system, 'recognizer'):
                    if system.face_cascade is not None and system.recognizer is not None:
                        system.face_recognition_thread = threading.Thread(
                            target=system.face_recognition_loop,
                            daemon=True
                        )
                        system.face_recognition_thread.start()
                        print("[OK] 人脸识别服务已启动")
                    else:
                        print("[WARN] 人脸识别组件未初始化（跳过）")
                else:
                    print("[WARN] 人脸识别功能不可用（跳过）")
            except Exception as e:
                print(f"[WARN] 人脸识别服务启动失败: {e}")
            
            # 启动距离测量线程（如果可用）
            try:
                if hasattr(system, 'distance_measurement_loop'):
                    system.distance_thread = threading.Thread(
                        target=system.distance_measurement_loop,
                        daemon=True
                    )
                    system.distance_thread.start()
                    print("[OK] 距离测量服务已启动")
                else:
                    print("[WARN] 距离测量功能不可用（跳过）")
            except Exception as e:
                print(f"[WARN] 距离测量服务启动失败: {e}")
        else:
            # 正常模式：初始化完成，但不启动GUI
            print("[OK] 训练系统初始化成功（后台模式）")
            print("     注意：GUI界面不会启动，仅提供Web接口")
        
        training_system = system
        print("[OK] 训练系统已成功初始化并连接到Web服务器")
        return True
        
    except ImportError as e:
        print(f"[ERROR] 无法导入训练系统模块: {e}")
        print("        请确保 Football_Training_System.py 在同一目录下")
        return False
    except Exception as e:
        import traceback
        print(f"[ERROR] 训练系统初始化失败: {e}")
        print("\n详细错误信息：")
        traceback.print_exc()
        print("\n可能的原因：")
        print("   1. 硬件未连接（GPIO、摄像头等）")
        print("   2. 依赖库未安装（RPi.GPIO, opencv-python等）")
        print("   3. 配置文件缺失")
        print("   4. 权限问题（需要root权限访问GPIO）")
        print("\n[INFO] Web服务器将继续运行，但只能提供默认数据")
        print("       建议通过以下方式启动完整系统：")
        print("       python3 Football_Training_System.py")
        print("       或者检查硬件连接和依赖安装\n")
        return False

@app.route('/')
def index():
    """首页"""
    return render_template('homepage.html')

@app.route('/playground.html')
@app.route('/球场.html')
@app.route('/Sportsfield.html')
def stadium():
    """球场实时信息页面"""
    # 优先使用新文件 playground.html
    for template_name in ['playground.html', 'Sportsfield.html', '球场.html']:
        if os.path.exists(os.path.join('templates', template_name)):
            return render_template(template_name)
    return "页面不存在", 404

@app.route('/成员.html')
def members():
    """成员简介页面"""
    return render_template('成员.html')

@app.route('/排名.html')
def ranking():
    """进球排名页面"""
    return render_template('排名.html')

# 个人页面路由
@app.route('/<name>.html')
def player_page(name):
    """个人页面路由"""
    template_name = f'{name}.html'
    if os.path.exists(os.path.join('templates', template_name)):
        return render_template(template_name)
    else:
        return "页面不存在", 404

# ========== API接口 ==========

@app.route('/api/status')
def get_status():
    """获取系统状态"""
    if training_system is None:
        # 返回默认状态，而不是错误
        return jsonify({
            'system_running': False,
            'training_active': False,
            'face_recognized': False,
            'current_player': None,
            'current_distance': 0.0,
            'training_start_time': None,
            'training_duration': '00:00:00',
            'message': '训练系统未初始化，请通过 Football_Training_System.py 启动系统'
        }), 200
    
    try:
        status = {
            'system_running': training_system.system_running,
            'training_active': training_system.training_active,
            'face_recognized': training_system.face_recognized,
            'current_player': None,  # 可以从face_dict中获取
            'current_distance': round(training_system.current_distance, 2),
            'training_start_time': None,
            'training_duration': '00:00:00'
        }
        
        # 计算训练时长
        if training_system.training_active and training_system.training_start_time:
            elapsed = datetime.now() - training_system.training_start_time
            status['training_start_time'] = training_system.training_start_time.strftime('%Y-%m-%d %H:%M:%S')
            status['training_duration'] = str(elapsed).split('.')[0]
        
        return jsonify(status)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/shooting-data')
def get_shooting_data():
    """获取射门数据"""
    if training_system is None:
        return jsonify({
            'shooting_distances': [],
            'total_shots': 0,
            'latest_distance': None,
            'all_distances': [],
            'message': '训练系统未初始化'
        }), 200
    
    try:
        data = {
            'shooting_distances': training_system.shooting_distances,
            'total_shots': len(training_system.shooting_distances),
            'latest_distance': round(training_system.shooting_distances[-1], 2) if training_system.shooting_distances else None,
            'all_distances': [round(d, 2) for d in training_system.shooting_distances]
        }
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/goal-data')
def get_goal_data():
    """获取进球数据"""
    if training_system is None:
        return jsonify({
            'goal_count': 0,
            'total_goals': 0,
            'message': '训练系统未初始化'
        }), 200
    
    try:
        data = {
            'goal_count': training_system.goal_count,
            'total_goals': training_system.goal_count
        }
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/training-summary')
def get_training_summary():
    """获取训练摘要数据"""
    if training_system is None:
        return jsonify({
            'goal_count': 0,
            'shooting_count': 0,
            'shooting_distances': [],
            'average_distance': 0,
            'max_distance': 0,
            'min_distance': 0,
            'training_active': False,
            'training_duration': '00:00:00',
            'message': '训练系统未初始化'
        }), 200
    
    try:
        summary = {
            'goal_count': training_system.goal_count,
            'shooting_count': len(training_system.shooting_distances),
            'shooting_distances': [round(d, 2) for d in training_system.shooting_distances],
            'average_distance': round(sum(training_system.shooting_distances) / len(training_system.shooting_distances), 2) if training_system.shooting_distances else 0,
            'max_distance': round(max(training_system.shooting_distances), 2) if training_system.shooting_distances else 0,
            'min_distance': round(min(training_system.shooting_distances), 2) if training_system.shooting_distances else 0,
            'training_active': training_system.training_active,
            'training_duration': '00:00:00'
        }
        
        # 计算训练时长
        if training_system.training_active and training_system.training_start_time:
            elapsed = datetime.now() - training_system.training_start_time
            summary['training_duration'] = str(elapsed).split('.')[0]
        
        return jsonify(summary)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/real-time')
def get_real_time_data():
    """获取实时数据（所有数据一起返回）"""
    if training_system is None:
        # 返回默认数据，而不是错误
        return jsonify({
            'system_running': False,
            'training_active': False,
            'face_recognized': False,
            'face_recognized_player': '未识别',
            'goal_count': 0,
            'current_distance': 0.0,
            'shooting_distances': [],
            'total_shots': 0,
            'latest_shooting_distance': None,
            'training_duration': '00:00:00',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'message': '训练系统未初始化，请通过 Football_Training_System.py 启动系统'
        }), 200
    
    try:
        # 获取当前识别到的玩家名称
        current_player = "未识别"
        if training_system.face_recognized and hasattr(training_system, 'face_status_label'):
            try:
                status_text = training_system.face_status_label.cget("text")
                if "人脸识别: " in status_text:
                    current_player = status_text.replace("人脸识别: ", "")
                    if current_player in ["识别中...", "已停止"]:
                        current_player = "未识别"
            except:
                pass
        
        data = {
            'system_running': training_system.system_running,
            'training_active': training_system.training_active,
            'face_recognized': training_system.face_recognized,
            'face_recognized_player': current_player,
            'goal_count': training_system.goal_count,
            'current_distance': round(training_system.current_distance, 2),
            'shooting_distances': [round(d, 2) for d in training_system.shooting_distances],
            'total_shots': len(training_system.shooting_distances),
            'latest_shooting_distance': round(training_system.shooting_distances[-1], 2) if training_system.shooting_distances else None,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 计算训练时长
        if training_system.training_active and training_system.training_start_time:
            elapsed = datetime.now() - training_system.training_start_time
            data['training_duration'] = str(elapsed).split('.')[0]
        else:
            data['training_duration'] = '00:00:00'
        
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-training-data', methods=['POST'])
def save_training_data():
    """保存训练数据到排名系统（接收来自训练系统的数据）"""
    if training_system is None:
        return jsonify({'error': '训练系统未初始化'}), 500
    
    try:
        data = request.json
        period = data.get('period', 'daily')  # daily, weekly, monthly
        
        # 从请求中获取球员数据
        player_name = data.get('player_name')
        goals = data.get('goals', 0)
        play_time = data.get('playTime', 0)
        
        # 如果没有提供球员名称，尝试从训练系统获取
        if not player_name:
            if hasattr(training_system, 'recognized_player_name') and training_system.recognized_player_name:
                player_name = training_system.recognized_player_name
            elif training_system.face_recognized and hasattr(training_system, 'face_status_label'):
                try:
                    status_text = training_system.face_status_label.cget("text")
                    if "人脸识别: " in status_text:
                        player_name = status_text.replace("人脸识别: ", "")
                        if player_name in ["识别中...", "已停止"]:
                            player_name = None
                except:
                    pass
        
        if not player_name:
            return jsonify({'error': '无法确定球员身份'}), 400
        
        if goals <= 0 and play_time <= 0:
            return jsonify({'error': '没有可保存的训练数据'}), 400
        
        # 准备保存的数据
        save_data = {
            'name': player_name,
            'goals': goals,
            'playTime': play_time
        }
        
        return jsonify({
            'success': True,
            'message': '训练数据已接收，等待前端同步',
            'data': save_data,
            'period': period,
            'note': '前端排名页面会自动同步并累计此数据'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get-training-summary-for-save')
def get_training_summary_for_save():
    """获取训练摘要数据（用于保存到排名）"""
    if training_system is None:
        return jsonify({
            'player_name': None,
            'goals': 0,
            'playTime': 0,
            'training_duration': '00:00:00',
            'message': '训练系统未初始化'
        }), 200
    
    try:
        # 优先使用最后一次训练的数据（如果训练已完成）
        if hasattr(training_system, 'last_training_data') and training_system.last_training_data.get('completed'):
            last_data = training_system.last_training_data
            summary = {
                'player_name': last_data.get('player_name'),
                'goals': last_data.get('goals', 0),
                'playTime': last_data.get('playTime', 0),
                'training_duration': last_data.get('training_duration', '00:00:00'),
                'shooting_count': len(training_system.shooting_distances),
                'training_active': training_system.training_active,
                'from_last_session': True  # 标记数据来自上次训练
            }
        else:
            # 训练进行中，使用实时数据
            # 获取当前球员名称（优先使用recognized_player_name）
            current_player = "未识别"
            if hasattr(training_system, 'recognized_player_name') and training_system.recognized_player_name:
                current_player = training_system.recognized_player_name
            elif training_system.face_recognized and hasattr(training_system, 'face_status_label'):
                try:
                    status_text = training_system.face_status_label.cget("text")
                    if "人脸识别: " in status_text:
                        current_player = status_text.replace("人脸识别: ", "")
                        if current_player in ["识别中...", "已停止"]:
                            current_player = "未识别"
                except:
                    pass
            
            # 计算训练时长（秒）
            training_duration_seconds = 0
            training_duration_str = '00:00:00'
            if training_system.training_start_time:
                training_duration = datetime.now() - training_system.training_start_time
                training_duration_seconds = int(training_duration.total_seconds())
                training_duration_str = str(training_duration).split('.')[0]
            
            summary = {
                'player_name': current_player if current_player != "未识别" else None,
                'goals': training_system.goal_count,
                'playTime': training_duration_seconds,
                'training_duration': training_duration_str,
                'shooting_count': len(training_system.shooting_distances),
                'training_active': training_system.training_active,
                'from_last_session': False
            }
        
        return jsonify(summary)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # 开发模式运行
    import argparse
    
    parser = argparse.ArgumentParser(description='足球训练系统Web服务器')
    parser.add_argument('--headless', action='store_true', 
                       help='以无GUI模式初始化训练系统（仅Web模式）')
    parser.add_argument('--no-init', action='store_true',
                       help='不初始化训练系统，仅运行Web服务器')
    args = parser.parse_args()
    
    print("=" * 60)
    print("足球训练系统 Web 服务器")
    print("=" * 60)
    
    # 尝试初始化训练系统
    if not args.no_init:
        print("\n尝试初始化训练系统...")
        if init_training_system(headless=args.headless):
            print("[OK] 训练系统已成功初始化")
        else:
            print("[ERROR] 训练系统初始化失败，将使用默认数据模式")
            print("\n[INFO] 提示：")
            print("       - 如果硬件可用，检查连接和配置")
            print("       - 建议通过以下方式启动完整系统：")
            print("         python3 Football_Training_System.py")
            print("       - 或者使用 --headless 参数尝试无GUI模式：")
            print("         python3 web_app.py --headless")
    else:
        print("\n[WARN] 跳过训练系统初始化（仅Web服务器模式）")
        print("       API将返回默认数据")
    
    print("\n" + "=" * 60)
    print("Web服务器启动中...")
    print("访问地址: http://0.0.0.0:5000")
    print("本地访问: http://localhost:5000")
    if training_system:
        print("[OK] 训练系统已连接")
    else:
        print("[WARN] 训练系统未连接（使用默认数据）")
    print("=" * 60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)

