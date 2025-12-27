"""
笔记读取窗口
用于读取指定笔记
"""

import logging
import sys
from pathlib import Path
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QTextEdit, QMessageBox
)
from PyQt5.QtCore import Qt

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.obsidian_writer import ObsidianWriter

logger = logging.getLogger(__name__)


class NoteReaderWindow(QDialog):
    """笔记读取窗口类"""

    def __init__(self, obsidian_writer: ObsidianWriter, parent=None):
        """
        初始化笔记读取窗口

        Args:
            obsidian_writer: Obsidian 写入器
            parent: 父窗口
        """
        super().__init__(parent)
        self.obsidian_writer = obsidian_writer
        self.setWindowTitle("读取笔记")
        self.setMinimumWidth(800)
        self.setMinimumHeight(600)

        self._init_ui()

    def _init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout(self)

        # 笔记路径输入
        path_layout = QHBoxLayout()
        path_label = QLabel("笔记路径:")
        path_layout.addWidget(path_label)

        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("请输入笔记路径（相对于仓库根目录）")
        path_layout.addWidget(self.path_edit)

        read_button = QPushButton("读取")
        read_button.clicked.connect(self._read_note)
        path_layout.addWidget(read_button)

        layout.addLayout(path_layout)

        # 内容显示区
        self.content_edit = QTextEdit()
        self.content_edit.setReadOnly(True)
        self.content_edit.setPlaceholderText("笔记内容将显示在这里...")
        layout.addWidget(self.content_edit)

        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)

    def _read_note(self):
        """读取笔记"""
        note_path = self.path_edit.text().strip()

        if not note_path:
            QMessageBox.warning(self, "警告", "请输入笔记路径")
            return

        try:
            content = self.obsidian_writer.read_note(note_path)

            if content:
                self.content_edit.setPlainText(content)
                logger.info(f"读取笔记: {note_path}")
            else:
                QMessageBox.warning(self, "警告", f"未找到笔记: {note_path}")

        except Exception as e:
            logger.error(f"读取笔记失败: {e}")
            QMessageBox.critical(self, "错误", f"读取笔记失败:\n{str(e)}")
