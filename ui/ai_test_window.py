"""
AI 测试窗口
用于测试 AI 连接
"""

import logging
import sys
from pathlib import Path
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
    QTextEdit, QLabel, QMessageBox, QProgressBar
)
from PyQt5.QtCore import QThread, pyqtSignal

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.summary_manager import Summarizer

logger = logging.getLogger(__name__)


class AITestThread(QThread):
    """AI 测试线程"""

    test_completed = pyqtSignal(bool, str)

    def __init__(self, summarizer):
        """
        初始化 AI 测试线程

        Args:
            summarizer: 摘要生成器
        """
        super().__init__()
        self.summarizer = summarizer

    def run(self):
        """运行 AI 测试"""
        try:
            if self.summarizer.is_ai_available():
                result = self.summarizer.test_ai_connection()
                if result:
                    self.test_completed.emit(True, "AI 连接测试成功！")
                else:
                    self.test_completed.emit(False, "AI 连接测试失败，请检查配置")
            else:
                self.test_completed.emit(False, "AI 服务不可用，请检查 API Key 配置")
        except Exception as e:
            logger.error(f"AI 测试失败: {e}")
            self.test_completed.emit(False, f"AI 测试失败:\n{str(e)}")


class AITestWindow(QDialog):
    """AI 测试窗口类"""

    def __init__(self, summarizer: Summarizer, parent=None):
        """
        初始化 AI 测试窗口

        Args:
            summarizer: 摘要生成器
            parent: 父窗口
        """
        super().__init__(parent)
        self.summarizer = summarizer
        self.setWindowTitle("测试 AI 连接")
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)

        self._init_ui()
        self._check_ai_status()

    def _init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout(self)

        # AI 状态标签
        self.status_label = QLabel("AI 状态: 检测中...")
        self.status_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(self.status_label)

        # 配置信息
        self.info_edit = QTextEdit()
        self.info_edit.setReadOnly(True)
        self.info_edit.setMaximumHeight(150)
        self.info_edit.setPlaceholderText("AI 配置信息...")
        layout.addWidget(self.info_edit)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.test_button = QPushButton("测试连接")
        self.test_button.clicked.connect(self._test_connection)
        button_layout.addWidget(self.test_button)

        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)

    def _check_ai_status(self):
        """检查 AI 状态"""
        if self.summarizer.is_ai_available():
            self.status_label.setText("AI 状态: 可用")
            self.status_label.setStyleSheet("color: green; font-size: 14px; font-weight: bold;")
            self.test_button.setEnabled(True)
        else:
            self.status_label.setText("AI 状态: 不可用")
            self.status_label.setStyleSheet("color: red; font-size: 14px; font-weight: bold;")
            self.test_button.setEnabled(False)

        # 显示配置信息
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from src.config import config_manager
        summary_config = config_manager.get_summary_config()

        info_text = f"""AI 提供商: {summary_config.get('ai', {}).get('provider', 'N/A')}
AI 模型: {summary_config.get('ai', {}).get('model', 'N/A')}
API Key: {'已配置' if summary_config.get('ai', {}).get('api_key') else '未配置'}
摘要方法: {summary_config.get('method', 'N/A')}
"""
        self.info_edit.setPlainText(info_text)

    def _test_connection(self):
        """测试 AI 连接"""
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.test_button.setEnabled(False)

        # 创建测试线程
        self.test_thread = AITestThread(self.summarizer)
        self.test_thread.test_completed.connect(self._on_test_completed)
        self.test_thread.finished.connect(self._on_test_finished)
        self.test_thread.start()

    def _on_test_completed(self, success: bool, message: str):
        """
        测试完成回调

        Args:
            success: 是否成功
            message: 消息内容
        """
        if success:
            QMessageBox.information(self, "成功", message)
            logger.info("AI 连接测试成功")
        else:
            QMessageBox.warning(self, "失败", message)
            logger.warning(f"AI 连接测试失败: {message}")

    def _on_test_finished(self):
        """测试完成"""
        self.progress_bar.setVisible(False)
        self.test_button.setEnabled(True)
