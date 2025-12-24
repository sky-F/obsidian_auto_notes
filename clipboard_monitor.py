import time
import threading
import pyperclip
from config import config_manager
from note_generator import note_generator
from logger import logger

class ClipboardMonitor:
    """
    剪贴板监控类，负责实时监控剪贴板内容并触发笔记生成
    """
    
    def __init__(self):
        """
        初始化剪贴板监控器
        """
        self.is_monitoring = False
        self.monitor_thread = None
        self.last_clipboard_content = ""
        self.monitor_interval = config_manager.get('monitor_interval', 5)
        self.monitor_enabled = config_manager.get('monitor_enabled', True)
    
    def start_monitoring(self):
        """
        开始监控剪贴板
        """
        if not self.is_monitoring and self.monitor_enabled:
            self.is_monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitor_clipboard, daemon=True)
            self.monitor_thread.start()
            logger.info("剪贴板监控已启动")
            return True
        return False
    
    def stop_monitoring(self):
        """
        停止监控剪贴板
        """
        self.is_monitoring = False
        if self.monitor_thread:
            # 等待线程结束
            self.monitor_thread.join(timeout=1)
        logger.info("剪贴板监控已停止")
        return True
    
    def _monitor_clipboard(self):
        """
        监控剪贴板内容的线程函数
        """
        while self.is_monitoring:
            try:
                # 读取剪贴板内容
                current_content = pyperclip.paste()
                
                # 检查内容是否有变化
                if current_content and current_content != self.last_clipboard_content:
                    logger.info("检测到剪贴板内容变化")
                    # 只更新最新剪贴板内容，不自动生成笔记
                    self.last_clipboard_content = current_content
                
                # 等待监控间隔
                time.sleep(self.monitor_interval)
            except Exception as e:
                logger.error(f"剪贴板监控出错: {e}")
                # 避免异常导致监控停止，继续监控
                time.sleep(self.monitor_interval)
    
    def _handle_clipboard_content(self, content):
        """
        处理剪贴板内容
        
        Args:
            content: 剪贴板内容
        """
        try:
            # 生成剪贴板笔记
            file_path = note_generator.generate_clipboard_note(content)
            if file_path:
                logger.info(f"剪贴板笔记生成成功: {file_path}")
            else:
                logger.error("剪贴板笔记生成失败")
        except Exception as e:
            logger.error(f"处理剪贴板内容失败: {e}")
    
    def get_latest_clipboard_content(self):
        """
        获取最新的剪贴板内容
        
        Returns:
            str: 最新的剪贴板内容
        """
        return self.last_clipboard_content
    
    def update_config(self):
        """
        更新配置
        """
        old_interval = self.monitor_interval
        old_enabled = self.monitor_enabled
        
        self.monitor_interval = config_manager.get('monitor_interval', 5)
        self.monitor_enabled = config_manager.get('monitor_enabled', True)
        
        # 如果监控间隔发生变化，重启监控
        if old_interval != self.monitor_interval and self.is_monitoring:
            self.stop_monitoring()
            self.start_monitoring()
        
        # 如果监控状态发生变化，相应调整监控
        if old_enabled != self.monitor_enabled:
            if self.monitor_enabled:
                self.start_monitoring()
            else:
                self.stop_monitoring()
    
    def get_status(self):
        """
        获取监控状态
        
        Returns:
            dict: 监控状态
        """
        return {
            'is_monitoring': self.is_monitoring,
            'monitor_interval': self.monitor_interval,
            'monitor_enabled': self.monitor_enabled
        }

# 全局剪贴板监控实例
clipboard_monitor = ClipboardMonitor()