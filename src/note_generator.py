"""
笔记生成模块
负责将内容转换为 Obsidian Markdown 笔记格式
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from .config import config_manager
from .utils import (
    extract_title_from_content,
    extract_tags_from_content,
    generate_filename,
    get_current_timestamp,
    format_content_length
)

logger = logging.getLogger(__name__)


class NoteGenerator:
    """笔记生成器类"""

    def __init__(self):
        """初始化笔记生成器"""
        self.obsidian_config = config_manager.get_obsidian_config()

    def generate_note(
        self,
        content: str,
        title: Optional[str] = None,
        tags: Optional[List[str]] = None,
        source: str = 'manual',
        folder: Optional[str] = None
    ) -> Dict[str, str]:
        """
        生成笔记

        Args:
            content: 笔记内容
            title: 笔记标题（可选）
            tags: 标签列表（可选）
            source: 来源（clipboard/mcp/manual）
            folder: 目标文件夹（可选）

        Returns:
            包含笔记信息的字典
        """
        if not content or not content.strip():
            logger.warning("内容为空，无法生成笔记")
            return {
                'status': 'failed',
                'error': '内容为空'
            }

        # 提取或生成标题
        if not title:
            title = extract_title_from_content(content)

        # 提取或使用标签
        if not tags:
            tags = extract_tags_from_content(content)

        # 确定目标文件夹
        target_folder = folder or self.obsidian_config.get('default_folder', 'AI对话')

        # 生成文件名
        naming_rule = self.obsidian_config.get('naming_rule', '{date}_{title}')
        filename = generate_filename(title, naming_rule)
        filename = f"{filename}.md"

        # 生成笔记内容
        note_content = self._format_note_content(
            content=content,
            title=title,
            tags=tags,
            source=source
        )

        logger.info(f"笔记生成成功: {title}, 来源: {source}, 长度: {format_content_length(content)}")

        return {
            'status': 'success',
            'title': title,
            'filename': filename,
            'folder': target_folder,
            'content': note_content,
            'tags': tags,
            'source': source,
            'created_at': get_current_timestamp()
        }

    def _format_note_content(
        self,
        content: str,
        title: str,
        tags: List[str],
        source: str
    ) -> str:
        """
        格式化笔记内容

        Args:
            content: 原始内容
            title: 标题
            tags: 标签列表
            source: 来源

        Returns:
            格式化后的 Markdown 内容
        """
        # 构建元数据
        metadata_lines = ['---']
        metadata_lines.append(f"created: {get_current_timestamp()}")

        if tags:
            tags_str = ', '.join([f'"{tag}"' for tag in tags])
            metadata_lines.append(f"tags: [{tags_str}]")

        metadata_lines.append(f"source: {source}")
        metadata_lines.append('---')

        # 构建笔记主体
        note_lines = metadata_lines.copy()
        note_lines.append('')
        note_lines.append(f"# {title}")
        note_lines.append('')

        # 添加内容摘要占位符（稍后填充）
        note_lines.append('## 内容摘要')
        note_lines.append('')
        note_lines.append('> 待生成摘要...')
        note_lines.append('')

        # 添加原始内容
        note_lines.append('## 原始内容')
        note_lines.append('')
        note_lines.append(content)

        return '\n'.join(note_lines)

    def update_note_summary(
        self,
        note_content: str,
        summary: str
    ) -> str:
        """
        更新笔记摘要

        Args:
            note_content: 原始笔记内容
            summary: 摘要内容

        Returns:
            更新后的笔记内容
        """
        # 查找并替换摘要部分
        lines = note_content.split('\n')
        in_summary_section = False
        summary_start_idx = -1
        summary_end_idx = -1

        for i, line in enumerate(lines):
            if line.strip() == '## 内容摘要':
                in_summary_section = True
                summary_start_idx = i
            elif in_summary_section and line.startswith('## '):
                summary_end_idx = i
                break

        if summary_start_idx >= 0:
            if summary_end_idx < 0:
                summary_end_idx = len(lines)

            # 替换摘要部分
            new_lines = lines[:summary_start_idx + 2]
            new_lines.append('')
            new_lines.append(summary)
            new_lines.append('')
            new_lines.extend(lines[summary_end_idx:])
            return '\n'.join(new_lines)

        return note_content

    def generate_batch_notes(
        self,
        contents: List[str],
        titles: Optional[List[str]] = None,
        tags_list: Optional[List[List[str]]] = None,
        source: str = 'batch'
    ) -> List[Dict[str, str]]:
        """
        批量生成笔记

        Args:
            contents: 内容列表
            titles: 标题列表（可选）
            tags_list: 标签列表列表（可选）
            source: 来源

        Returns:
            笔记信息列表
        """
        results = []
        for i, content in enumerate(contents):
            title = titles[i] if titles and i < len(titles) else None
            tags = tags_list[i] if tags_list and i < len(tags_list) else None
            result = self.generate_note(content, title, tags, source)
            results.append(result)

        logger.info(f"批量生成笔记完成: {len(results)} 条")
        return results

    def extract_key_points(self, content: str, max_points: int = 5) -> List[str]:
        """
        从内容中提取关键点（简单实现）

        Args:
            content: 内容
            max_points: 最大关键点数量

        Returns:
            关键点列表
        """
        import re
        sentences = re.split(r'[。！？.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        # 简单的启发式：选择较长的句子
        sentences.sort(key=len, reverse=True)
        return sentences[:max_points]

    def create_quick_note(
        self,
        content: str,
        source: str = 'quick'
    ) -> Dict[str, str]:
        """
        快速创建笔记（简化版）

        Args:
            content: 内容
            source: 来源

        Returns:
            笔记信息
        """
        return self.generate_note(
            content=content,
            source=source
        )
