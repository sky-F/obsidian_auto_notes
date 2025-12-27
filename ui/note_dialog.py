"""
笔记对话框
用于创建和编辑笔记
"""

import logging
import sys
from pathlib import Path
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QTextEdit, QPushButton, QCheckBox, QLabel, QProgressBar,
    QMessageBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.note_generator import NoteGenerator
from src.obsidian_writer import ObsidianWriter
from src.summary_manager import Summarizer

logger = logging.getLogger(__name__)


class SummaryThread(QThread):
    """摘要生成线程"""

    summary_generated = pyqtSignal(str)
    summary_failed = pyqtSignal(str)

    def __init__(self, summarizer, content):
        """
        初始化摘要线程

        Args:
            summarizer: 摘要生成器
            content: 内容
        """
        super().__init__()
        self.summarizer = summarizer
        self.content = content

    def run(self):
        """运行摘要生成"""
        try:
            summary = self.summarizer.summarize(self.content)
            self.summary_generated.emit(summary)
        except Exception as e:
            logger.error(f"摘要生成失败: {e}")
            self.summary_failed.emit(str(e))


class NoteDialog(QDialog):
    """笔记对话框类"""

    def __init__(self, note_generator, obsidian_writer, summarizer, content: str = "", parent=None):
        """
        初始化笔记对话框

        Args:
            note_generator: 笔记生成器
            obsidian_writer: Obsidian 写入器
            summarizer: 摘要生成器
            content: 初始内容
            parent: 父窗口
        """
        super().__init__(parent)
        self.note_generator = note_generator
        self.obsidian_writer = obsidian_writer
        self.summarizer = summarizer
        self.initial_content = content

        self.setWindowTitle("创建笔记")
        self.setMinimumWidth(800)
        self.setMinimumHeight(600)

        self._init_ui()
        self._load_content()

    def _init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout(self)

        # 笔记信息表单
        form_layout = QFormLayout()

        # 标题
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("笔记标题（可选）")
        form_layout.addRow("标题:", self.title_edit)

        # 标签
        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("标签，用逗号分隔（可选）")
        form_layout.addRow("标签:", self.tags_edit)

        # 文件夹
        self.folder_edit = QLineEdit()
        self.folder_edit.setPlaceholderText("目标文件夹（可选）")
        form_layout.addRow("文件夹:", self.folder_edit)

        layout.addLayout(form_layout)

        # 内容编辑区
        content_label = QLabel("内容:")
        layout.addWidget(content_label)

        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("请输入笔记内容...")
        layout.addWidget(self.content_edit)

        # 摘要选项
        summary_layout = QHBoxLayout()

        self.generate_summary_checkbox = QCheckBox("生成摘要")
        self.generate_summary_checkbox.setChecked(True)
        summary_layout.addWidget(self.generate_summary_checkbox)

        summary_layout.addStretch()

        # 生成摘要按钮
        self.generate_summary_button = QPushButton("生成摘要")
        self.generate_summary_button.clicked.connect(self._generate_summary)
        summary_layout.addWidget(self.generate_summary_button)

        layout.addLayout(summary_layout)

        # 摘要预览区
        self.summary_edit = QTextEdit()
        self.summary_edit.setMaximumHeight(150)
        self.summary_edit.setPlaceholderText("摘要预览...")
        self.summary_edit.setReadOnly(True)
        layout.addWidget(self.summary_edit)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.create_button = QPushButton("创建笔记")
        self.create_button.clicked.connect(self._create_note)
        button_layout.addWidget(self.create_button)

        cancel_button = QPushButton("取消")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)

        layout.addLayout(button_layout)

    def _load_content(self):
        """加载初始内容"""
        if self.initial_content:
            self.content_edit.setPlainText(self.initial_content)

    def _generate_summary(self):
        """生成摘要"""
        content = self.content_edit.toPlainText().strip()

        if not content:
            QMessageBox.warning(self, "警告", "请先输入内容")
            return

        # 显示进度条
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.generate_summary_button.setEnabled(False)

        # 创建摘要线程
        self.summary_thread = SummaryThread(self.summarizer, content)
        self.summary_thread.summary_generated.connect(self._on_summary_generated)
        self.summary_thread.summary_failed.connect(self._on_summary_failed)
        self.summary_thread.finished.connect(self._on_summary_finished)
        self.summary_thread.start()

    def _on_summary_generated(self, summary: str):
        """
        摘要生成成功回调

        Args:
            summary: 摘要内容
        """
        self.summary_edit.setPlainText(summary)
        logger.info("摘要生成成功")

    def _on_summary_failed(self, error: str):
        """
        摘要生成失败回调

        Args:
            error: 错误信息
        """
        QMessageBox.critical(self, "错误", f"摘要生成失败:\n{error}")

    def _on_summary_finished(self):
        """摘要生成完成"""
        self.progress_bar.setVisible(False)
        self.generate_summary_button.setEnabled(True)

    def _create_note(self):
        """创建笔记"""
        content = self.content_edit.toPlainText().strip()

        if not content:
            QMessageBox.warning(self, "警告", "内容不能为空")
            return

        # 获取参数
        title = self.title_edit.text().strip() or None
        tags_str = self.tags_edit.text().strip()
        tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()] if tags_str else None
        folder = self.folder_edit.text().strip() or None

        # 显示进度条
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.create_button.setEnabled(False)

        try:
            # 生成笔记
            note_info = self.note_generator.generate_note(
                content=content,
                title=title,
                tags=tags,
                source='tray',
                folder=folder
            )

            if note_info['status'] != 'success':
                raise Exception(note_info.get('error', '未知错误'))

            # 生成摘要
            if self.generate_summary_checkbox.isChecked():
                summary = self.summary_edit.toPlainText().strip()
                if summary:
                    note_info['content'] = self.note_generator.update_note_summary(
                        note_info['content'],
                        summary
                    )

            # 写入 Obsidian
            write_result = self.obsidian_writer.write_note(
                content=note_info['content'],
                filename=note_info['filename'],
                folder=note_info['folder']
            )

            if write_result['status'] != 'success':
                raise Exception(write_result.get('error', '未知错误'))

            # 成功
            QMessageBox.information(
                self,
                "成功",
                f"笔记创建成功！\n\n"
                f"标题: {note_info['title']}\n"
                f"文件名: {write_result['filename']}\n"
                f"路径: {write_result['note_path']}"
            )

            logger.info(f"笔记创建成功: {write_result['note_path']}")

            # 清空内容
            self.content_edit.clear()
            self.title_edit.clear()
            self.tags_edit.clear()
            self.summary_edit.clear()

            self.accept()

        except Exception as e:
            logger.error(f"创建笔记失败: {e}")
            QMessageBox.critical(self, "错误", f"创建笔记失败:\n{str(e)}")
        finally:
            self.progress_bar.setVisible(False)
            self.create_button.setEnabled(True)
