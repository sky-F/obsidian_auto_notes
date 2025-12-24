import logging
import os
from config import config_manager

class Logger:
    """
    日志管理类，负责配置和管理日志记录
    """
    
    def __init__(self):
        """
        初始化日志管理器
        """
        # 获取配置
        self.log_level = config_manager.get('log_level', 'INFO')
        self.log_file = config_manager.get('log_file_path')
        
        # 创建日志目录
        log_dir = os.path.dirname(self.log_file)
        if not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
        
        # 配置日志
        self.logger = logging.getLogger('obsidian_auto_notes')
        self.logger.setLevel(self._get_log_level())
        
        # 避免重复添加处理器
        if not self.logger.handlers:
            # 文件处理器
            file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
            file_handler.setLevel(self._get_log_level())
            
            # 控制台处理器
            console_handler = logging.StreamHandler()
            console_handler.setLevel(self._get_log_level())
            
            # 日志格式
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            # 添加处理器
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def _get_log_level(self):
        """
        获取日志级别对应的logging常量
        
        Returns:
            int: logging常量
        """
        log_level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR
        }
        return log_level_map.get(self.log_level.upper(), logging.INFO)
    
    def debug(self, message):
        """
        记录DEBUG级别的日志
        
        Args:
            message: 日志消息
        """
        self.logger.debug(message)
    
    def info(self, message):
        """
        记录INFO级别的日志
        
        Args:
            message: 日志消息
        """
        self.logger.info(message)
    
    def warning(self, message):
        """
        记录WARNING级别的日志
        
        Args:
            message: 日志消息
        """
        self.logger.warning(message)
    
    def error(self, message):
        """
        记录ERROR级别的日志
        
        Args:
            message: 日志消息
        """
        self.logger.error(message)
    
    def exception(self, message):
        """
        记录异常信息
        
        Args:
            message: 日志消息
        """
        self.logger.exception(message)
    
    def update_config(self):
        """
        更新日志配置
        """
        # 更新日志级别
        self.log_level = config_manager.get('log_level', 'INFO')
        self.log_file = config_manager.get('log_file_path')
        
        # 更新日志记录器级别
        self.logger.setLevel(self._get_log_level())
        
        # 更新处理器级别
        for handler in self.logger.handlers:
            handler.setLevel(self._get_log_level())

# 全局日志实例
logger = Logger()