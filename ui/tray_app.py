"""
托盘应用主模块
提供 Windows 系统托盘界面
"""

import sys
import logging
import signal
from PyQt5.QtWidgets import (
    QApplication, QSystemTrayIcon, QMenu, QAction, QMessageBox,
    QWidget, QVBoxLayout, QTextEdit, QPushButton, QLabel, QLineEdit
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QPoint
from PyQt5.QtGui import QIcon, QCursor

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import config_manager
from src.note_generator import NoteGenerator
from src.obsidian_writer import ObsidianWriter
from src.summary_manager import Summarizer
from src.clipboard_monitor import ClipboardMonitor
from ui.config_dialog import ConfigDialog
from ui.note_dialog import NoteDialog
from ui.notes_list_window import NotesListWindow
from ui.note_reader_window import NoteReaderWindow
from ui.search_window import SearchWindow
from ui.ai_test_window import AITestWindow

logger = logging.getLogger(__name__)


class TrayApp:
    """托盘应用类"""

    def __init__(self):
        """初始化托盘应用"""
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)

        # 设置信号处理，允许 Ctrl+C 中断
        signal.signal(signal.SIGINT, signal.SIG_DFL)

        # 初始化组件
        self.note_generator = NoteGenerator()
        self.obsidian_writer = ObsidianWriter()
        self.summarizer = Summarizer()
        self.clipboard_monitor = ClipboardMonitor()

        # 创建托盘图标
        self.tray_icon = QSystemTrayIcon()

        # 设置托盘图标（使用默认图标）
        self.tray_icon.setIcon(self._create_icon())

        # 显示托盘提示
        self.tray_icon.setToolTip("Obsidian 智能笔记助手")

        # 连接信号
        self.tray_icon.activated.connect(self._on_tray_activated)

        # 显示托盘图标
        self.tray_icon.show()

        logger.info("托盘应用已启动")

    def _create_icon(self):
        """创建托盘图标"""
        from PyQt5.QtGui import QPixmap, QPainter, QColor
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setBrush(QColor(66, 133, 244))
        painter.drawEllipse(0, 0, 64, 64)
        painter.setPen(Qt.white)
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "O")
        painter.end()
        return QIcon(pixmap)

    def _on_tray_activated(self, reason):
        """
        托盘图标被激活时的处理

        Args:
            reason: 激活原因
        """
        logger.info(f"托盘图标被激活，原因: {reason}")
        if reason == QSystemTrayIcon.DoubleClick:
            self._list_notes()
        elif reason == QSystemTrayIcon.Context:
            logger.info("右键点击，重新创建并显示菜单")
            self._create_and_show_menu()

    def _create_and_show_menu(self):
        """创建并显示菜单"""
        menu = QMenu()

        # 创建笔记
        create_note_action = QAction("创建笔记")
        create_note_action.triggered.connect(self._create_note)
        menu.addAction(create_note_action)

        # 列出笔记
        list_notes_action = QAction("列出笔记")
        list_notes_action.triggered.connect(self._list_notes)
        menu.addAction(list_notes_action)

        # 读取笔记
        read_note_action = QAction("读取笔记")
        read_note_action.triggered.connect(self._read_note)
        menu.addAction(read_note_action)

        # 搜索笔记
        search_notes_action = QAction("搜索笔记")
        search_notes_action.triggered.connect(self._search_notes)
        menu.addAction(search_notes_action)

        menu.addSeparator()

        # 测试 AI 连接
        test_ai_action = QAction("测试 AI 连接")
        test_ai_action.triggered.connect(self._test_ai_connection)
        menu.addAction(test_ai_action)

        # 设置仓库路径
        set_vault_action = QAction("设置仓库路径")
        set_vault_action.triggered.connect(self._set_vault_path)
        menu.addAction(set_vault_action)

        # 配置设置
        config_action = QAction("配置设置")
        config_action.triggered.connect(self._open_config_dialog)
        menu.addAction(config_action)

        menu.addSeparator()

        # 启动/停止剪贴板监听
        clipboard_toggle_action = QAction("启动剪贴板监听")
        clipboard_toggle_action.setCheckable(True)
        clipboard_toggle_action.setChecked(self.clipboard_monitor.is_running())
        clipboard_toggle_action.triggered.connect(self._toggle_clipboard_monitor)
        menu.addAction(clipboard_toggle_action)

        menu.addSeparator()

        # 退出
        exit_action = QAction("退出")
        exit_action.triggered.connect(self._exit_app)
        menu.addAction(exit_action)

        logger.info(f"临时菜单创建完成，菜单项数量: {len(menu.actions())}")
        
        # 显示菜单
        cursor_pos = QCursor.pos()
        menu.exec_(cursor_pos)

    def _create_note(self):
        """创建笔记"""
        dialog = NoteDialog(self.note_generator, self.obsidian_writer, self.summarizer)
        dialog.exec_()

    def _list_notes(self):
        """列出笔记"""
        window = NotesListWindow(self.obsidian_writer)
        window.show()

    def _read_note(self):
        """读取笔记"""
        dialog = NoteReaderWindow(self.obsidian_writer)
        dialog.exec_()

    def _search_notes(self):
        """搜索笔记"""
        window = SearchWindow(self.obsidian_writer)
        window.show()

    def _test_ai_connection(self):
        """测试 AI 连接"""
        window = AITestWindow(self.summarizer)
        window.show()

    def _set_vault_path(self):
        """设置仓库路径"""
        from PyQt5.QtWidgets import QInputDialog

        current_path = self.obsidian_writer.get_vault_path() or ""
        vault_path, ok = QInputDialog.getText(
            None,
            "设置 Obsidian 仓库路径",
            "请输入 Obsidian 仓库路径:",
            text=current_path
        )

        if ok and vault_path:
            self.obsidian_writer.set_vault_path(vault_path)
            if self.obsidian_writer.is_valid_vault():
                QMessageBox.information(
                    None,
                    "成功",
                    f"仓库路径设置成功:\n{vault_path}"
                )
            else:
                QMessageBox.warning(
                    None,
                    "警告",
                    f"路径已设置，但可能不是有效的 Obsidian 仓库:\n{vault_path}"
                )

    def _open_config_dialog(self):
        """打开配置对话框"""
        dialog = ConfigDialog()
        dialog.exec_()

    def _toggle_clipboard_monitor(self):
        """切换剪贴板监听状态"""
        if self.clipboard_monitor.is_running():
            # 停止剪贴板监听
            self.clipboard_monitor.stop()
            self._show_tray_message("剪贴板监听已停止")
        else:
            # 启动剪贴板监听
            def on_new_content(content):
                logger.info(f"检测到新内容: {len(content)} 字符")
                self._create_note_from_clipboard(content)

            if self.clipboard_monitor.start(on_new_content):
                self._show_tray_message("剪贴板监听已启动")
            else:
                QMessageBox.warning(None, "错误", "启动剪贴板监听失败")

    def _create_note_from_clipboard(self, content: str):
        """
        从剪贴板内容创建笔记

        Args:
            content: 剪贴板内容
        """
        # 询问用户是否创建笔记
        reply = QMessageBox.question(
            None,
            "创建笔记",
            f"检测到新内容（{len(content)} 字符），是否创建笔记？",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            dialog = NoteDialog(
                self.note_generator,
                self.obsidian_writer,
                self.summarizer,
                content
            )
            dialog.exec_()

    def _show_tray_message(self, message: str):
        """
        显示托盘消息

        Args:
            message: 消息内容
        """
        self.tray_icon.showMessage(
            "Obsidian 笔记助手",
            message,
            QSystemTrayIcon.Information,
            3000
        )

    def _exit_app(self):
        """退出应用"""
        # 停止剪贴板监听
        if self.clipboard_monitor.is_running():
            self.clipboard_monitor.stop()

        # 退出应用
        self.tray_icon.hide()
        self.app.quit()
        logger.info("托盘应用已退出")

    def run(self):
        """运行应用"""
        return self.app.exec_()


def run_tray_app():
    """运行托盘应用"""
    app = TrayApp()
    return app.run()
