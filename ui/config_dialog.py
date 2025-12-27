"""
配置对话框
用于查看和修改配置
"""

import logging
import sys
from pathlib import Path
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QSpinBox, QComboBox, QPushButton, QTabWidget, QWidget,
    QTextEdit, QCheckBox, QFileDialog, QMessageBox
)
from PyQt5.QtCore import Qt

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.config import config_manager

logger = logging.getLogger(__name__)


class ConfigDialog(QDialog):
    """配置对话框类"""

    def __init__(self, parent=None):
        """
        初始化配置对话框

        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.setWindowTitle("配置设置")
        self.setMinimumWidth(600)
        self.setMinimumHeight(500)
        self._init_ui()
        self._load_config()

    def _init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout(self)

        # 创建选项卡
        self.tab_widget = QTabWidget()

        # Obsidian 配置选项卡
        self.obsidian_tab = self._create_obsidian_tab()
        self.tab_widget.addTab(self.obsidian_tab, "Obsidian")

        # 运行模式配置选项卡
        self.mode_tab = self._create_mode_tab()
        self.tab_widget.addTab(self.mode_tab, "运行模式")

        # 摘要配置选项卡
        self.summary_tab = self._create_summary_tab()
        self.tab_widget.addTab(self.summary_tab, "摘要")

        # 日志配置选项卡
        self.logging_tab = self._create_logging_tab()
        self.tab_widget.addTab(self.logging_tab, "日志")

        layout.addWidget(self.tab_widget)

        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        save_button = QPushButton("保存")
        save_button.clicked.connect(self._save_config)
        button_layout.addWidget(save_button)

        cancel_button = QPushButton("取消")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)

        layout.addLayout(button_layout)

    def _create_obsidian_tab(self) -> QWidget:
        """
        创建 Obsidian 配置选项卡

        Returns:
            配置选项卡窗口
        """
        widget = QWidget()
        layout = QFormLayout(widget)

        # 仓库路径
        self.vault_path_edit = QLineEdit()
        self.vault_path_edit.setPlaceholderText("请输入 Obsidian 仓库路径")

        vault_path_layout = QHBoxLayout()
        vault_path_layout.addWidget(self.vault_path_edit)

        browse_button = QPushButton("浏览...")
        browse_button.clicked.connect(self._browse_vault_path)
        vault_path_layout.addWidget(browse_button)

        layout.addRow("仓库路径:", vault_path_layout)

        # 默认文件夹
        self.default_folder_edit = QLineEdit()
        self.default_folder_edit.setPlaceholderText("默认文件夹")
        layout.addRow("默认文件夹:", self.default_folder_edit)

        # 文件命名规则
        self.naming_rule_edit = QLineEdit()
        self.naming_rule_edit.setPlaceholderText("{date}_{title}")
        layout.addRow("文件命名规则:", self.naming_rule_edit)

        return widget

    def _create_mode_tab(self) -> QWidget:
        """
        创建运行模式配置选项卡

        Returns:
            配置选项卡窗口
        """
        widget = QWidget()
        layout = QFormLayout(widget)

        # 运行模式
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["mcp", "clipboard", "hybrid", "manual"])
        layout.addRow("运行模式:", self.mode_combo)

        # 剪贴板检查间隔
        self.check_interval_spin = QSpinBox()
        self.check_interval_spin.setRange(1, 60)
        self.check_interval_spin.setSuffix(" 秒")
        layout.addRow("剪贴板检查间隔:", self.check_interval_spin)

        # 最小内容长度
        self.min_length_spin = QSpinBox()
        self.min_length_spin.setRange(0, 10000)
        self.min_length_spin.setSuffix(" 字符")
        layout.addRow("最小内容长度:", self.min_length_spin)

        return widget

    def _create_summary_tab(self) -> QWidget:
        """
        创建摘要配置选项卡

        Returns:
            配置选项卡窗口
        """
        widget = QWidget()
        layout = QFormLayout(widget)

        # 摘要方法
        self.summary_method_combo = QComboBox()
        self.summary_method_combo.addItems(["offline", "ai", "hybrid"])
        layout.addRow("摘要方法:", self.summary_method_combo)

        # 离线算法
        self.offline_algorithm_combo = QComboBox()
        self.offline_algorithm_combo.addItems(["textrank", "tfidf", "bert"])
        layout.addRow("离线算法:", self.offline_algorithm_combo)

        # BERT 模型路径
        self.bert_model_path_edit = QLineEdit()
        self.bert_model_path_edit.setPlaceholderText("./models/bert-base-chinese")
        layout.addRow("BERT 模型路径:", self.bert_model_path_edit)

        # AI 提供商
        self.ai_provider_combo = QComboBox()
        self.ai_provider_combo.addItems(["openai", "azure", "custom"])
        layout.addRow("AI 提供商:", self.ai_provider_combo)

        # AI 模型
        self.ai_model_edit = QLineEdit()
        self.ai_model_edit.setPlaceholderText("gpt-3.5-turbo")
        layout.addRow("AI 模型:", self.ai_model_edit)

        # API Key
        self.api_key_edit = QLineEdit()
        self.api_key_edit.setEchoMode(QLineEdit.Password)
        self.api_key_edit.setPlaceholderText("请输入 API Key")
        layout.addRow("API Key:", self.api_key_edit)

        # 自定义 API 端点
        self.base_url_edit = QLineEdit()
        self.base_url_edit.setPlaceholderText("自定义 API 端点（可选）")
        layout.addRow("自定义 API 端点:", self.base_url_edit)

        # 摘要最大长度
        self.summary_max_length_spin = QSpinBox()
        self.summary_max_length_spin.setRange(50, 2000)
        self.summary_max_length_spin.setSuffix(" 字符")
        layout.addRow("摘要最大长度:", self.summary_max_length_spin)

        return widget

    def _create_logging_tab(self) -> QWidget:
        """
        创建日志配置选项卡

        Returns:
            配置选项卡窗口
        """
        widget = QWidget()
        layout = QFormLayout(widget)

        # 日志级别
        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"])
        layout.addRow("日志级别:", self.log_level_combo)

        # 日志文件路径
        self.log_file_edit = QLineEdit()
        self.log_file_edit.setPlaceholderText("./logs/app.log")
        layout.addRow("日志文件路径:", self.log_file_edit)

        return widget

    def _load_config(self):
        """加载配置到 UI"""
        # Obsidian 配置
        self.vault_path_edit.setText(config_manager.get('obsidian.vault_path', ''))
        self.default_folder_edit.setText(config_manager.get('obsidian.default_folder', 'AI对话'))
        self.naming_rule_edit.setText(config_manager.get('obsidian.naming_rule', '{date}_{title}'))

        # 运行模式配置
        mode = config_manager.get('mode.type', 'hybrid')
        index = self.mode_combo.findText(mode)
        if index >= 0:
            self.mode_combo.setCurrentIndex(index)

        self.check_interval_spin.setValue(config_manager.get('mode.clipboard.check_interval', 1))
        self.min_length_spin.setValue(config_manager.get('mode.clipboard.min_length', 50))

        # 摘要配置
        summary_method = config_manager.get('summary.method', 'hybrid')
        index = self.summary_method_combo.findText(summary_method)
        if index >= 0:
            self.summary_method_combo.setCurrentIndex(index)

        offline_algorithm = config_manager.get('summary.offline.algorithm', 'textrank')
        index = self.offline_algorithm_combo.findText(offline_algorithm)
        if index >= 0:
            self.offline_algorithm_combo.setCurrentIndex(index)

        self.bert_model_path_edit.setText(config_manager.get('summary.offline.model_path', './models/bert-base-chinese'))

        ai_provider = config_manager.get('summary.ai.provider', 'openai')
        index = self.ai_provider_combo.findText(ai_provider)
        if index >= 0:
            self.ai_provider_combo.setCurrentIndex(index)

        self.ai_model_edit.setText(config_manager.get('summary.ai.model', 'gpt-3.5-turbo'))
        self.api_key_edit.setText(config_manager.get('summary.ai.api_key', ''))
        self.base_url_edit.setText(config_manager.get('summary.ai.base_url', ''))
        self.summary_max_length_spin.setValue(config_manager.get('summary.ai.max_length', 200))

        # 日志配置
        log_level = config_manager.get('logging.level', 'INFO')
        index = self.log_level_combo.findText(log_level)
        if index >= 0:
            self.log_level_combo.setCurrentIndex(index)

        self.log_file_edit.setText(config_manager.get('logging.file', './logs/app.log'))

    def _save_config(self):
        """保存配置"""
        try:
            # Obsidian 配置
            config_manager.set('obsidian.vault_path', self.vault_path_edit.text())
            config_manager.set('obsidian.default_folder', self.default_folder_edit.text())
            config_manager.set('obsidian.naming_rule', self.naming_rule_edit.text())

            # 运行模式配置
            config_manager.set('mode.type', self.mode_combo.currentText())
            config_manager.set('mode.clipboard.check_interval', self.check_interval_spin.value())
            config_manager.set('mode.clipboard.min_length', self.min_length_spin.value())

            # 摘要配置
            config_manager.set('summary.method', self.summary_method_combo.currentText())
            config_manager.set('summary.offline.algorithm', self.offline_algorithm_combo.currentText())
            config_manager.set('summary.offline.model_path', self.bert_model_path_edit.text())
            config_manager.set('summary.ai.provider', self.ai_provider_combo.currentText())
            config_manager.set('summary.ai.model', self.ai_model_edit.text())
            config_manager.set('summary.ai.api_key', self.api_key_edit.text())
            config_manager.set('summary.ai.base_url', self.base_url_edit.text())
            config_manager.set('summary.ai.max_length', self.summary_max_length_spin.value())

            # 日志配置
            config_manager.set('logging.level', self.log_level_combo.currentText())
            config_manager.set('logging.file', self.log_file_edit.text())

            # 保存到文件
            config_manager.save()

            QMessageBox.information(self, "成功", "配置已保存")
            logger.info("配置已保存")
            self.accept()

        except Exception as e:
            logger.error(f"保存配置失败: {e}")
            QMessageBox.critical(self, "错误", f"保存配置失败:\n{str(e)}")

    def _browse_vault_path(self):
        """浏览选择仓库路径"""
        vault_path = QFileDialog.getExistingDirectory(
            self,
            "选择 Obsidian 仓库",
            self.vault_path_edit.text()
        )

        if vault_path:
            self.vault_path_edit.setText(vault_path)
