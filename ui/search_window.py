"""
搜索窗口
用于搜索 Obsidian 笔记
"""

import logging
import sys
from pathlib import Path
from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QListWidget, QMessageBox, QTextEdit, QSplitter, QWidget
)
from PyQt5.QtCore import Qt

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.obsidian_writer import ObsidianWriter

logger = logging.getLogger(__name__)


class SearchWindow(QMainWindow):
    """搜索窗口类"""

    def __init__(self, obsidian_writer: ObsidianWriter, parent=None):
        """
        初始化搜索窗口

        Args:
            obsidian_writer: Obsidian 写入器
            parent: 父窗口
        """
        super().__init__(parent)
        self.obsidian_writer = obsidian_writer
        self.setWindowTitle("搜索笔记")
        self.setMinimumSize(900, 600)

        self._init_ui()

    def _init_ui(self):
        """初始化 UI"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)

        # 搜索框
        search_layout = QHBoxLayout()
        search_label = QLabel("关键词:")
        search_layout.addWidget(search_label)

        self.keyword_edit = QLineEdit()
        self.keyword_edit.setPlaceholderText("输入搜索关键词...")
        self.keyword_edit.returnPressed.connect(self._search_notes)
        search_layout.addWidget(self.keyword_edit)

        search_button = QPushButton("搜索")
        search_button.clicked.connect(self._search_notes)
        search_layout.addWidget(search_button)

        layout.addLayout(search_layout)

        # 分割器
        splitter = QSplitter(Qt.Horizontal)

        # 搜索结果列表
        self.results_list = QListWidget()
        self.results_list.itemClicked.connect(self._on_result_selected)
        splitter.addWidget(self.results_list)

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

        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.close)
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)

    def _search_notes(self):
        """搜索笔记"""
        keyword = self.keyword_edit.text().strip()

        if not keyword:
            QMessageBox.warning(self, "警告", "请输入搜索关键词")
            return

        try:
            notes = self.obsidian_writer.search_notes(keyword)

            self.results_list.clear()
            for note in notes:
                self.results_list.addItem(note)

            if notes:
                logger.info(f"搜索到 {len(notes)} 个匹配的笔记")
            else:
                QMessageBox.information(self, "提示", f"未找到包含 '{keyword}' 的笔记")

        except Exception as e:
            logger.error(f"搜索笔记失败: {e}")
            QMessageBox.critical(self, "错误", f"搜索笔记失败:\n{str(e)}")

    def _on_result_selected(self, item):
        """
        搜索结果被选中时的处理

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
        current_item = self.results_list.currentItem()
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
