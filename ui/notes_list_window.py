"""
笔记列表窗口
显示 Obsidian 仓库中的所有笔记
"""

import logging
import sys
from pathlib import Path
from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QListWidget, QPushButton,
    QLineEdit, QLabel, QMessageBox, QSplitter, QTextEdit, QWidget
)
from PyQt5.QtCore import Qt

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.obsidian_writer import ObsidianWriter

logger = logging.getLogger(__name__)


class NotesListWindow(QMainWindow):
    """笔记列表窗口类"""

    def __init__(self, obsidian_writer: ObsidianWriter, parent=None):
        """
        初始化笔记列表窗口

        Args:
            obsidian_writer: Obsidian 写入器
            parent: 父窗口
        """
        super().__init__(parent)
        self.obsidian_writer = obsidian_writer
        self.setWindowTitle("笔记列表")
        self.setMinimumSize(900, 600)

        self._init_ui()
        self._load_notes()

    def _init_ui(self):
        """初始化 UI"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)

        # 搜索框
        search_layout = QHBoxLayout()
        search_label = QLabel("搜索:")
        search_layout.addWidget(search_label)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("输入关键词搜索...")
        self.search_edit.textChanged.connect(self._filter_notes)
        search_layout.addWidget(self.search_edit)

        refresh_button = QPushButton("刷新")
        refresh_button.clicked.connect(self._load_notes)
        search_layout.addWidget(refresh_button)

        layout.addLayout(search_layout)

        # 分割器
        splitter = QSplitter(Qt.Horizontal)

        # 笔记列表
        self.notes_list = QListWidget()
        self.notes_list.itemClicked.connect(self._on_note_selected)
        splitter.addWidget(self.notes_list)

        # 笔记预览
        self.preview_edit = QTextEdit()
        self.preview_edit.setReadOnly(True)
        self.preview_edit.setPlaceholderText("选择笔记查看预览...")
        splitter.addWidget(self.preview_edit)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)

        layout.addWidget(splitter)

        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        open_button = QPushButton("打开笔记")
        open_button.clicked.connect(self._open_note)
        button_layout.addWidget(open_button)

        delete_button = QPushButton("删除笔记")
        delete_button.clicked.connect(self._delete_note)
        button_layout.addWidget(delete_button)

        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.close)
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)

    def _load_notes(self):
        """加载笔记列表"""
        try:
            notes = self.obsidian_writer.list_notes()
            self.all_notes = notes

            self.notes_list.clear()
            for note in notes:
                self.notes_list.addItem(note)

            logger.info(f"加载了 {len(notes)} 个笔记")

        except Exception as e:
            logger.error(f"加载笔记列表失败: {e}")
            QMessageBox.critical(self, "错误", f"加载笔记列表失败:\n{str(e)}")

    def _filter_notes(self):
        """过滤笔记"""
        keyword = self.search_edit.text().lower()

        self.notes_list.clear()
        for note in self.all_notes:
            if keyword in note.lower():
                self.notes_list.addItem(note)

    def _on_note_selected(self, item):
        """
        笔记被选中时的处理

        Args:
            item: 列表项
        """
        note_path = item.text()
        content = self.obsidian_writer.read_note(note_path)

        if content:
            self.preview_edit.setPlainText(content)
        else:
            self.preview_edit.setPlainText("无法读取笔记内容")

    def _open_note(self):
        """打开选中的笔记"""
        current_item = self.notes_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "警告", "请先选择一个笔记")
            return

        note_path = current_item.text()
        content = self.obsidian_writer.read_note(note_path)

        if content:
            self.preview_edit.setPlainText(content)
            logger.info(f"打开笔记: {note_path}")
        else:
            QMessageBox.warning(self, "警告", f"无法读取笔记: {note_path}")

    def _delete_note(self):
        """删除选中的笔记"""
        current_item = self.notes_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "警告", "请先选择一个笔记")
            return

        note_path = current_item.text()

        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除笔记吗？\n\n{note_path}",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            if self.obsidian_writer.delete_note(note_path):
                QMessageBox.information(self, "成功", "笔记已删除")
                self._load_notes()
                self.preview_edit.clear()
                logger.info(f"删除笔记: {note_path}")
            else:
                QMessageBox.critical(self, "错误", "删除笔记失败")
