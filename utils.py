import os
import time
import re
from datetime import datetime

class Utils:
    """
    工具函数类，提供通用的工具函数
    """
    
    @staticmethod
    def get_current_time(format_str='%Y-%m-%d %H:%M:%S'):
        """
        获取当前时间
        
        Args:
            format_str: 时间格式字符串
            
        Returns:
            str: 格式化后的当前时间
        """
        return datetime.now().strftime(format_str)
    
    @staticmethod
    def get_current_date(format_str='%Y-%m-%d'):
        """
        获取当前日期
        
        Args:
            format_str: 日期格式字符串
            
        Returns:
            str: 格式化后的当前日期
        """
        return datetime.now().strftime(format_str)
    
    @staticmethod
    def get_current_timestamp():
        """
        获取当前时间戳
        
        Returns:
            float: 当前时间戳
        """
        return time.time()
    
    @staticmethod
    def create_directory(directory_path):
        """
        创建目录，如果目录已存在则不执行任何操作
        
        Args:
            directory_path: 目录路径
            
        Returns:
            bool: 创建成功返回True，失败返回False
        """
        try:
            os.makedirs(directory_path, exist_ok=True)
            return True
        except Exception as e:
            print(f"创建目录失败: {e}")
            return False
    
    @staticmethod
    def check_directory_exists(directory_path):
        """
        检查目录是否存在
        
        Args:
            directory_path: 目录路径
            
        Returns:
            bool: 目录存在返回True，否则返回False
        """
        return os.path.isdir(directory_path)
    
    @staticmethod
    def check_file_exists(file_path):
        """
        检查文件是否存在
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 文件存在返回True，否则返回False
        """
        return os.path.isfile(file_path)
    
    @staticmethod
    def remove_extra_empty_lines(text):
        """
        去除文本中多余的空行
        
        Args:
            text: 原始文本
            
        Returns:
            str: 处理后的文本
        """
        return re.sub(r'\n{3,}', '\n\n', text.strip())
    
    @staticmethod
    def format_filename(filename):
        """
        格式化文件名，去除或替换非法字符
        
        Args:
            filename: 原始文件名
            
        Returns:
            str: 格式化后的文件名
        """
        # 替换非法字符
        illegal_chars = r'[<>:"/\\|?*]'
        formatted_filename = re.sub(illegal_chars, '_', filename)
        # 去除首尾空格
        formatted_filename = formatted_filename.strip()
        # 限制文件名长度
        if len(formatted_filename) > 100:
            formatted_filename = formatted_filename[:100]
        return formatted_filename
    
    @staticmethod
    def extract_ai_tool_name(text):
        """
        从文本中提取AI工具名称
        
        Args:
            text: 包含AI对话的文本
            
        Returns:
            str: AI工具名称，如果无法提取则返回'default'
        """
        # 常见AI工具名称
        ai_tools = ['ChatGPT', 'Bard', 'Claude', 'Gemini', 'TraeAI', 'GPT-4', 'GPT-3.5', '文心一言', '通义千问', '豆包']
        
        # 遍历AI工具名称，检查是否在文本中出现
        for tool in ai_tools:
            if tool in text:
                return tool
        
        return 'default'
    
    @staticmethod
    def get_note_title(text):
        """
        从文本中提取笔记标题
        
        Args:
            text: 原始文本
            
        Returns:
            str: 笔记标题
        """
        # 尝试从第一行提取标题
        lines = text.strip().split('\n')
        if lines:
            # 取第一行作为标题，限制长度
            title = lines[0].strip()
            if len(title) > 50:
                title = title[:50] + '...'
            return title
        return f'笔记_{Utils.get_current_time("%Y%m%d_%H%M%S")}'
    
    @staticmethod
    def read_file(file_path, encoding='utf-8'):
        """
        读取文件内容
        
        Args:
            file_path: 文件路径
            encoding: 文件编码
            
        Returns:
            str: 文件内容，如果读取失败返回空字符串
        """
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except Exception as e:
            print(f"读取文件失败: {e}")
            return ''
    
    @staticmethod
    def write_file(file_path, content, encoding='utf-8'):
        """
        写入文件内容
        
        Args:
            file_path: 文件路径
            content: 要写入的内容
            encoding: 文件编码
            
        Returns:
            bool: 写入成功返回True，失败返回False
        """
        try:
            # 确保目录存在
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
            
            with open(file_path, 'w', encoding=encoding) as f:
                f.write(content)
            return True
        except Exception as e:
            print(f"写入文件失败: {e}")
            return False

# 全局工具实例
utils = Utils()