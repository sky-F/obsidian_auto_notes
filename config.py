import json
import os


class ConfigManager:
    """
    配置管理类，负责配置文件的读取和写入
    """

    def __init__(self):
        """
        初始化配置管理器
        """
        # 配置文件路径
        self.config_file = os.path.join(os.path.dirname(__file__), 'config.json')
        # 默认配置
        self.default_config = {
            'obsidian_vault_path': '',
            'trae_session_folder': '',
            'monitor_interval': 5,  # 监控间隔，单位秒
            'log_level': 'INFO',  # 日志级别：DEBUG, INFO, WARNING, ERROR
            'log_file_path': os.path.join(os.path.dirname(__file__), 'logs', 'app.log'),
            'mcp_server_host': 'localhost',
            'mcp_server_port': 8000,
            'monitor_enabled': True  # 是否启用剪贴板监控
        }
        # 当前配置
        self.config = self.load_config()

    def load_config(self):
        """
        加载配置文件
        
        Returns:
            dict: 配置字典
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                # 合并默认配置和用户配置，确保所有配置项都存在
                for key, value in self.default_config.items():
                    if key not in config:
                        config[key] = value
                return config
            else:
                # 配置文件不存在，返回默认配置
                return self.default_config.copy()
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return self.default_config.copy()

    def save_config(self):
        """
        保存配置到文件
        
        Returns:
            bool: 保存成功返回True，失败返回False
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False

    def get(self, key, default=None):
        """
        获取配置项
        
        Args:
            key: 配置项键名
            default: 默认值
            
        Returns:
            配置项值
        """
        return self.config.get(key, default)

    def set(self, key, value):
        """
        设置配置项
        
        Args:
            key: 配置项键名
            value: 配置项值
        """
        self.config[key] = value
        self.save_config()

    def reset(self):
        """
        重置配置为默认值
        """
        self.config = self.default_config.copy()
        self.save_config()


# 全局配置实例
config_manager = ConfigManager()
