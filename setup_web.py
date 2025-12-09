#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web应用设置脚本
用于创建templates目录并复制HTML文件
"""

import os
import shutil

def setup_web_app():
    """设置Web应用目录结构"""
    
    # 创建templates目录
    templates_dir = 'templates'
    if not os.path.exists(templates_dir):
        os.makedirs(templates_dir)
        print(f"✓ 创建目录: {templates_dir}")
    else:
        print(f"✓ 目录已存在: {templates_dir}")
    
    # 复制HTML文件到templates目录
    source_dir = os.path.join('网页', '网页')
    if os.path.exists(source_dir):
        html_files = [f for f in os.listdir(source_dir) if f.endswith('.html')]
        copied_count = 0
        
        for html_file in html_files:
            src_path = os.path.join(source_dir, html_file)
            dst_path = os.path.join(templates_dir, html_file)
            
            try:
                shutil.copy2(src_path, dst_path)
                print(f"✓ 复制文件: {html_file}")
                copied_count += 1
            except Exception as e:
                print(f"✗ 复制失败 {html_file}: {e}")
        
        print(f"\n总共复制了 {copied_count} 个HTML文件到 templates 目录")
    else:
        print(f"✗ 源目录不存在: {source_dir}")
        print("请确保HTML文件在 网页/网页/ 目录下")
    
    # 创建static目录（用于CSS、JS、图片等静态文件）
    static_dir = 'static'
    if not os.path.exists(static_dir):
        os.makedirs(static_dir)
        print(f"✓ 创建目录: {static_dir}")
    
    print("\n✓ Web应用设置完成！")
    print("\n下一步:")
    print("1. 安装依赖: pip install -r requirements.txt")
    print("2. 运行训练系统: python Football_Training_System.py")
    print("3. 访问Web界面: http://树莓派IP:5000")

if __name__ == "__main__":
    setup_web_app()

