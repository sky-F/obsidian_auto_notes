"""
配置管理模块
负责加载和管理应用程序配置
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class ConfigManager:
    """配置管理器类"""

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置管理器

        Args:
            config_path: 配置文件路径，默认为 config/config.yaml
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'config',
                'config.yaml'
            )
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self._load_config()

    def _load_config(self):
        """加载配置文件"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = yaml.safe_load(f) or {}
                logger.info(f"配置文件加载成功: {self.config_path}")
            else:
                logger.warning(f"配置文件不存在: {self.config_path}, 使用默认配置")
                self.config = self._get_default_config()
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            self.config = self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """
        获取默认配置

        Returns:
            默认配置字典
        """
        return {
            'obsidian': {
                'vault_path': '',
                'default_folder': 'AI对话',
                'naming_rule': '{date}_{title}'
            },
            'mode': {
                'type': 'hybrid',
                'clipboard': {
                    'check_interval': 1,
                    'min_length': 50
                },
                'mcp': {
                    'port': 3000,
                    'keywords': ['保存笔记', '记录对话', '创建笔记']
                }
            },
            'summary': {
                'method': 'hybrid',
                'offline': {
                    'algorithm': 'bert',
                    'model_path': './models/bert-base-chinese'
                },
                'ai': {
                    'provider': 'openai',
                    'model': 'gpt-3.5-turbo',
                    'api_key': '',
                    'max_length': 200
                }
            },
            'logging': {
                'level': 'INFO',
                'file': './logs/app.log'
            }
        }

    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项

        Args:
            key: 配置键，支持点号分隔的嵌套键，如 'obsidian.vault_path'
            default: 默认值

        Returns:
            配置值
        """
        keys = key.split('.')
        value = self.config
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def set(self, key: str, value: Any):
        """
        设置配置项

        Args:
            key: 配置键，支持点号分隔的嵌套键
            value: 配置值
        """
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value

    def save(self):
        """保存配置到文件"""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, allow_unicode=True, default_flow_style=False)
            logger.info(f"配置文件保存成功: {self.config_path}")
        except Exception as e:
            logger.error(f"保存配置文件失败: {e}")

    def get_obsidian_config(self) -> Dict[str, Any]:
        """获取Obsidian配置"""
        return self.get('obsidian', {})

    def get_mode_config(self) -> Dict[str, Any]:
        """获取运行模式配置"""
        return self.get('mode', {})

    def get_summary_config(self) -> Dict[str, Any]:
        """获取摘要配置"""
        return self.get('summary', {})

    def get_logging_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        return self.get('logging', {})


# 全局配置管理器实例
config_manager = ConfigManager()
