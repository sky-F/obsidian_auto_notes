import os
from config import config_manager
from utils import utils
from logger import logger

class StorageManager:
    """
    存储管理类，负责按来源分类存储笔记
    """
    
    def __init__(self):
        """
        初始化存储管理器
        """
        self.obsidian_vault_path = config_manager.get('obsidian_vault_path')
    
    def get_storage_path(self, content_source='clipboard', ai_tool_name='default'):
        """
        根据内容来源获取存储路径
        
        Args:
            content_source: 内容来源，可选值：'clipboard', 'ai'
            ai_tool_name: AI工具名称，当content_source为'ai'时使用
            
        Returns:
            str: 存储路径
        """
        if not self.obsidian_vault_path:
            logger.error("Obsidian Vault路径未配置")
            return None
        
        # 确保Obsidian Vault路径存在
        if not utils.check_directory_exists(self.obsidian_vault_path):
            logger.error(f"Obsidian Vault路径不存在: {self.obsidian_vault_path}")
            return None
        
        # 根据内容来源构建存储路径
        if content_source == 'clipboard':
            storage_path = os.path.join(self.obsidian_vault_path, '剪贴板')
        elif content_source == 'ai':
            storage_path = os.path.join(self.obsidian_vault_path, 'AI', ai_tool_name)
        else:
            storage_path = os.path.join(self.obsidian_vault_path, '其他')
        
        # 创建存储目录
        if not utils.create_directory(storage_path):
            logger.error(f"创建存储目录失败: {storage_path}")
            return None
        
        return storage_path
    
    def generate_note_filename(self, title, content_source='clipboard'):
        """
        生成笔记文件名
        
        Args:
            title: 笔记标题
            content_source: 内容来源
            
        Returns:
            str: 格式化后的文件名
        """
        # 格式化标题
        formatted_title = utils.format_filename(title)
        # 添加时间戳，确保文件名唯一
        timestamp = utils.get_current_time('%Y%m%d_%H%M%S')
        # 构建文件名
        if content_source == 'clipboard':
            filename = f"剪贴板_{timestamp}_{formatted_title}.md"
        else:
            filename = f"AI_{timestamp}_{formatted_title}.md"
        
        return filename
    
    def save_note(self, content, title=None, content_source='clipboard', ai_tool_name='default'):
        """
        保存笔记到指定路径
        
        Args:
            content: 笔记内容
            title: 笔记标题，如果为None则自动生成
            content_source: 内容来源
            ai_tool_name: AI工具名称
            
        Returns:
            str: 保存成功返回文件路径，失败返回None
        """
        # 获取存储路径
        storage_path = self.get_storage_path(content_source, ai_tool_name)
        if not storage_path:
            return None
        
        # 生成笔记标题
        if not title:
            title = utils.get_note_title(content)
        
        # 生成文件名
        filename = self.generate_note_filename(title, content_source)
        
        # 构建完整文件路径
        file_path = os.path.join(storage_path, filename)
        
        # 保存文件
        if utils.write_file(file_path, content):
            logger.info(f"笔记保存成功: {file_path}")
            return file_path
        else:
            logger.error(f"笔记保存失败: {file_path}")
            return None
    
    def update_config(self):
        """
        更新配置
        """
        self.obsidian_vault_path = config_manager.get('obsidian_vault_path')
    
    def get_note_count(self, content_source='clipboard', ai_tool_name='default'):
        """
        获取指定来源的笔记数量
        
        Args:
            content_source: 内容来源
            ai_tool_name: AI工具名称
            
        Returns:
            int: 笔记数量
        """
        storage_path = self.get_storage_path(content_source, ai_tool_name)
        if not storage_path:
            return 0
        
        try:
            # 获取目录下的所有.md文件
            files = [f for f in os.listdir(storage_path) if f.endswith('.md')]
            return len(files)
        except Exception as e:
            logger.error(f"获取笔记数量失败: {e}")
            return 0
    
    def get_recent_notes(self, content_source='clipboard', ai_tool_name='default', count=5):
        """
        获取最近的笔记列表
        
        Args:
            content_source: 内容来源
            ai_tool_name: AI工具名称
            count: 要获取的笔记数量
            
        Returns:
            list: 最近的笔记文件路径列表
        """
        storage_path = self.get_storage_path(content_source, ai_tool_name)
        if not storage_path:
            return []
        
        try:
            # 获取目录下的所有.md文件
            files = [f for f in os.listdir(storage_path) if f.endswith('.md')]
            # 按修改时间排序，最新的在前
            files.sort(key=lambda x: os.path.getmtime(os.path.join(storage_path, x)), reverse=True)
            # 取最近的count个文件
            recent_files = files[:count]
            # 构建完整路径
            recent_file_paths = [os.path.join(storage_path, f) for f in recent_files]
            return recent_file_paths
        except Exception as e:
            logger.error(f"获取最近笔记失败: {e}")
            return []
    
    def delete_note(self, file_path):
        """
        删除笔记
        
        Args:
            file_path: 笔记文件路径
            
        Returns:
            bool: 删除成功返回True，失败返回False
        """
        if not utils.check_file_exists(file_path):
            logger.error(f"笔记文件不存在: {file_path}")
            return False
        
        try:
            os.remove(file_path)
            logger.info(f"笔记删除成功: {file_path}")
            return True
        except Exception as e:
            logger.error(f"笔记删除失败: {e}")
            return False

# 全局存储管理实例
storage_manager = StorageManager()