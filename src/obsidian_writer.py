"""
Obsidian 写入模块
负责将笔记写入到 Obsidian 仓库
"""

import os
import logging
from pathlib import Path
from typing import Dict, Optional
import shutil

from .config import config_manager
from .utils import ensure_path_exists, is_valid_obsidian_vault

logger = logging.getLogger(__name__)


class ObsidianWriter:
    """Obsidian 写入器类"""

    def __init__(self, vault_path: Optional[str] = None):
        """
        初始化 Obsidian 写入器

        Args:
            vault_path: Obsidian 仓库路径（可选，默认从配置读取）
        """
        if vault_path:
            self.vault_path = Path(vault_path)
        else:
            vault_path = config_manager.get('obsidian.vault_path', '')
            self.vault_path = Path(vault_path) if vault_path else None

        self.default_folder = config_manager.get('obsidian.default_folder', 'AI对话')

        if self.vault_path:
            logger.info(f"Obsidian 写入器初始化，仓库路径: {self.vault_path}")
        else:
            logger.warning("未配置 Obsidian 仓库路径")

    def write_note(
        self,
        content: str,
        filename: str,
        folder: Optional[str] = None
    ) -> Dict[str, str]:
        """
        写入笔记到 Obsidian

        Args:
            content: 笔记内容
            filename: 文件名
            folder: 目标文件夹（可选）

        Returns:
            操作结果
        """
        if not self.vault_path:
            return {
                'status': 'failed',
                'error': '未配置 Obsidian 仓库路径'
            }

        if not self.vault_path.exists():
            return {
                'status': 'failed',
                'error': f'Obsidian 仓库不存在: {self.vault_path}'
            }

        # 确定目标文件夹
        target_folder = folder or self.default_folder
        target_dir = self.vault_path / target_folder

        # 创建目录
        if not ensure_path_exists(str(target_dir)):
            return {
                'status': 'failed',
                'error': f'创建目录失败: {target_dir}'
            }

        # 确保文件名以 .md 结尾
        if not filename.endswith('.md'):
            filename = f"{filename}.md"

        # 完整文件路径
        file_path = target_dir / filename

        # 处理文件名冲突
        if file_path.exists():
            base_name = filename[:-3]  # 移除 .md
            counter = 1
            while file_path.exists():
                new_filename = f"{base_name}_{counter}.md"
                file_path = target_dir / new_filename
                counter += 1
            filename = file_path.name
            logger.info(f"文件名冲突，使用新文件名: {filename}")

        try:
            # 写入文件
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

            logger.info(f"笔记写入成功: {file_path}")
            return {
                'status': 'success',
                'note_path': str(file_path),
                'filename': filename,
                'folder': target_folder
            }

        except Exception as e:
            logger.error(f"写入笔记失败: {e}")
            return {
                'status': 'failed',
                'error': str(e)
            }

    def write_note_with_summary(
        self,
        note_info: Dict[str, str],
        summary: str
    ) -> Dict[str, str]:
        """
        写入带摘要的笔记

        Args:
            note_info: 笔记信息（包含 content, filename, folder 等）
            summary: 摘要内容

        Returns:
            操作结果
        """
        from .note_generator import NoteGenerator

        # 更新笔记内容，添加摘要
        generator = NoteGenerator()
        updated_content = generator.update_note_summary(
            note_info['content'],
            summary
        )

        # 写入笔记
        return self.write_note(
            content=updated_content,
            filename=note_info['filename'],
            folder=note_info.get('folder')
        )

    def read_note(self, note_path: str) -> Optional[str]:
        """
        读取笔记内容

        Args:
            note_path: 笔记路径（相对于仓库根目录）

        Returns:
            笔记内容
        """
        if not self.vault_path:
            logger.warning("未配置 Obsidian 仓库路径")
            return None

        file_path = self.vault_path / note_path

        if not file_path.exists():
            logger.warning(f"笔记不存在: {file_path}")
            return None

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"读取笔记失败: {e}")
            return None

    def delete_note(self, note_path: str, backup: bool = True) -> bool:
        """
        删除笔记

        Args:
            note_path: 笔记路径（相对于仓库根目录）
            backup: 是否备份

        Returns:
            是否删除成功
        """
        if not self.vault_path:
            logger.warning("未配置 Obsidian 仓库路径")
            return False

        file_path = self.vault_path / note_path

        if not file_path.exists():
            logger.warning(f"笔记不存在: {file_path}")
            return False

        try:
            if backup:
                # 备份到 .trash 文件夹
                trash_dir = self.vault_path / '.trash'
                ensure_path_exists(str(trash_dir))
                backup_path = trash_dir / file_path.name
                shutil.move(str(file_path), str(backup_path))
                logger.info(f"笔记已备份到: {backup_path}")
            else:
                file_path.unlink()
                logger.info(f"笔记已删除: {file_path}")

            return True

        except Exception as e:
            logger.error(f"删除笔记失败: {e}")
            return False

    def list_notes(self, folder: Optional[str] = None) -> list:
        """
        列出笔记

        Args:
            folder: 文件夹（可选）

        Returns:
            笔记路径列表
        """
        if not self.vault_path:
            logger.warning("未配置 Obsidian 仓库路径")
            return []

        search_dir = self.vault_path / folder if folder else self.vault_path

        if not search_dir.exists():
            logger.warning(f"目录不存在: {search_dir}")
            return []

        notes = []
        for file_path in search_dir.rglob('*.md'):
            # 跳过隐藏文件和系统文件夹
            if any(part.startswith('.') for part in file_path.parts):
                continue

            relative_path = file_path.relative_to(self.vault_path)
            notes.append(str(relative_path))

        logger.info(f"找到 {len(notes)} 个笔记")
        return notes

    def search_notes(self, keyword: str) -> list:
        """
        搜索笔记

        Args:
            keyword: 关键词

        Returns:
            匹配的笔记路径列表
        """
        notes = self.list_notes()
        matched_notes = []

        for note_path in notes:
            content = self.read_note(note_path)
            if content and keyword.lower() in content.lower():
                matched_notes.append(note_path)

        logger.info(f"搜索到 {len(matched_notes)} 个匹配的笔记")
        return matched_notes

    def is_valid_vault(self) -> bool:
        """
        检查是否为有效的 Obsidian 仓库

        Returns:
            是否有效
        """
        if not self.vault_path:
            return False
        return is_valid_obsidian_vault(str(self.vault_path))

    def get_vault_path(self) -> Optional[str]:
        """
        获取仓库路径

        Returns:
            仓库路径字符串
        """
        return str(self.vault_path) if self.vault_path else None

    def set_vault_path(self, vault_path: str):
        """
        设置仓库路径

        Args:
            vault_path: 新的仓库路径
        """
        self.vault_path = Path(vault_path)
        config_manager.set('obsidian.vault_path', vault_path)
        logger.info(f"Obsidian 仓库路径已更新: {vault_path}")


# 全局 Obsidian 写入器实例
obsidian_writer = ObsidianWriter()
