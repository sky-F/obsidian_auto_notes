"""
工具函数模块
提供通用的辅助函数
"""

import os
import re
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple
import hashlib

logger = logging.getLogger(__name__)


def get_current_timestamp() -> str:
    """
    获取当前时间戳字符串

    Returns:
        格式化的时间戳字符串
    """
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def get_current_date() -> str:
    """
    获取当前日期字符串

    Returns:
        格式化的日期字符串
    """
    return datetime.now().strftime('%Y-%m-%d')


def sanitize_filename(filename: str, max_length: int = 100) -> str:
    """
    清理文件名，移除非法字符

    Args:
        filename: 原始文件名
        max_length: 最大长度

    Returns:
        清理后的文件名
    """
    illegal_chars = r'[<>:"/\\|?*]'
    filename = re.sub(illegal_chars, '_', filename)
    filename = filename.strip()
    if len(filename) > max_length:
        filename = filename[:max_length]
    return filename or 'untitled'


def generate_filename(title: str, naming_rule: str = '{date}_{title}') -> str:
    """
    根据命名规则生成文件名

    Args:
        title: 笔记标题
        naming_rule: 命名规则模板

    Returns:
        生成的文件名（不含扩展名）
    """
    date_str = get_current_date()
    timestamp = datetime.now().strftime('%H%M%S')

    filename = naming_rule.format(
        date=date_str,
        time=timestamp,
        title=sanitize_filename(title, max_length=50)
    )

    return sanitize_filename(filename)


def extract_title_from_content(content: str, max_length: int = 50) -> str:
    """
    从内容中提取标题

    Args:
        content: 文本内容
        max_length: 最大长度

    Returns:
        提取的标题
    """
    lines = content.strip().split('\n')
    for line in lines:
        line = line.strip()
        if line and not line.startswith('#'):
            title = line[:max_length]
            if len(line) > max_length:
                title += '...'
            return title
    return '未命名笔记'


def extract_tags_from_content(content: str) -> List[str]:
    """
    从内容中提取标签

    Args:
        content: 文本内容

    Returns:
        标签列表
    """
    tags = []
    tag_pattern = r'#([^\s#]+)'
    matches = re.findall(tag_pattern, content)
    tags.extend(matches)

    tech_keywords = ['Python', 'JavaScript', 'Java', 'C++', 'AI', '机器学习',
                     '深度学习', '算法', '数据结构', 'Web', '数据库', 'API',
                     'MCP', 'Obsidian', '前端', '后端', 'DevOps', '测试']
    for keyword in tech_keywords:
        if keyword in content:
            tags.append(keyword)

    return list(set(tags))


def format_content_length(content: str) -> str:
    """
    格式化内容长度描述

    Args:
        content: 文本内容

    Returns:
        格式化的长度描述
    """
    length = len(content)
    if length < 1000:
        return f"{length} 字符"
    elif length < 10000:
        return f"{length / 1000:.1f} 千字符"
    else:
        return f"{length / 10000:.1f} 万字符"


def create_directory(path: str) -> bool:
    """
    创建目录

    Args:
        path: 目录路径

    Returns:
        是否创建成功
    """
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"创建目录失败: {path}, 错误: {e}")
        return False


def ensure_path_exists(path: str) -> bool:
    """
    确保路径存在

    Args:
        path: 文件或目录路径

    Returns:
        路径是否存在或创建成功
    """
    path_obj = Path(path)
    if path_obj.exists():
        return True
    if path_obj.suffix:
        return create_directory(str(path_obj.parent))
    return create_directory(path)


def generate_content_hash(content: str) -> str:
    """
    生成内容哈希值

    Args:
        content: 文本内容

    Returns:
        MD5 哈希值
    """
    return hashlib.md5(content.encode('utf-8')).hexdigest()


def truncate_text(text: str, max_length: int = 200, suffix: str = '...') -> str:
    """
    截断文本

    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 截断后缀

    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def split_into_sentences(text: str) -> List[str]:
    """
    将文本分割为句子

    Args:
        text: 文本内容

    Returns:
        句子列表
    """
    sentences = re.split(r'[。！？.!?]+', text)
    return [s.strip() for s in sentences if s.strip()]


def extract_code_blocks(content: str) -> List[Tuple[str, str]]:
    """
    提取代码块

    Args:
        content: Markdown 内容

    Returns:
        代码块列表，每个元素为 (语言, 代码) 元组
    """
    code_blocks = []
    pattern = r'```(\w*)\n(.*?)```'
    matches = re.findall(pattern, content, re.DOTALL)
    for lang, code in matches:
        code_blocks.append((lang, code.strip()))
    return code_blocks


def remove_code_blocks(content: str) -> str:
    """
    移除代码块

    Args:
        content: Markdown 内容

    Returns:
        移除代码块后的内容
    """
    return re.sub(r'```.*?```', '', content, flags=re.DOTALL)


def is_valid_obsidian_vault(path: str) -> bool:
    """
    检查是否为有效的 Obsidian 仓库

    Args:
        path: 仓库路径

    Returns:
        是否有效
    """
    vault_path = Path(path)
    if not vault_path.exists() or not vault_path.is_dir():
        return False
    obsidian_folder = vault_path / '.obsidian'
    return obsidian_folder.exists() and obsidian_folder.is_dir()


def get_file_size_mb(file_path: str) -> float:
    """
    获取文件大小（MB）

    Args:
        file_path: 文件路径

    Returns:
        文件大小（MB）
    """
    try:
        size_bytes = Path(file_path).stat().st_size
        return size_bytes / (1024 * 1024)
    except Exception:
        return 0.0


def setup_logging(log_file: str, level: str = 'INFO'):
    """
    设置日志

    Args:
        log_file: 日志文件路径
        level: 日志级别
    """
    log_dir = os.path.dirname(log_file)
    if log_dir:
        ensure_path_exists(log_dir)

    log_level = getattr(logging, level.upper(), logging.INFO)

    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
