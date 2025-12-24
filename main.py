#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Obsidian自动生成笔记工具主程序入口

该工具可以实时监控剪贴板内容，并自动生成Markdown格式的Obsidian笔记，
同时支持MCP服务器模式，接收AI工具的"保存笔记"请求。
"""

import sys
import os
# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from logger import logger
from tray_menu import tray_menu

class App:
    """
    应用程序主类，负责初始化和启动各个模块
    """
    
    def __init__(self):
        """
        初始化应用程序
        """
        self.name = "Obsidian自动生成笔记"
        self.version = "1.0.0"
    
    def start(self):
        """
        启动应用程序
        
        Returns:
            bool: 启动成功返回True，失败返回False
        """
        try:
            logger.info(f"启动{self.name} v{self.version}")
            
            # 启动系统托盘菜单
            if tray_menu.start():
                logger.info(f"{self.name}已成功启动")
                return True
            else:
                logger.error(f"启动{self.name}失败")
                return False
        except Exception as e:
            logger.exception(f"启动应用程序时发生异常: {e}")
            return False
    
    def stop(self):
        """
        停止应用程序
        
        Returns:
            bool: 停止成功返回True，失败返回False
        """
        try:
            logger.info(f"停止{self.name}")
            
            # 停止系统托盘菜单
            if tray_menu.stop():
                logger.info(f"{self.name}已成功停止")
                return True
            else:
                logger.error(f"停止{self.name}失败")
                return False
        except Exception as e:
            logger.exception(f"停止应用程序时发生异常: {e}")
            return False

def main():
    """
    主函数
    """
    app = App()
    
    # 启动应用程序
    if app.start():
        # 等待应用程序退出
        try:
            # 这里可以添加一些等待逻辑，比如等待用户输入
            # 但由于我们使用了系统托盘菜单，所以可以直接让程序运行
            while tray_menu.is_running:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("收到键盘中断信号，退出程序")
            app.stop()
    else:
        logger.error("应用程序启动失败")
        sys.exit(1)

if __name__ == "__main__":
    main()