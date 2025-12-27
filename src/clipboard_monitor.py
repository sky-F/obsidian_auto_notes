"""
剪贴板监听模块
实时监听系统剪贴板变化
"""

import time
import logging
import threading
from typing import Callable, Optional
from queue import Queue

try:
    import pyperclip
except ImportError:
    pyperclip = None

from .config import config_manager
from .utils import format_content_length

logger = logging.getLogger(__name__)


class ClipboardMonitor:
    """剪贴板监听器类"""

    def __init__(self):
        """初始化剪贴板监听器"""
        if pyperclip is None:
            logger.error("未安装 pyperclip 库，剪贴板监听功能不可用")
            self.available = False
        else:
            self.available = True

        self.clipboard_config = config_manager.get('mode.clipboard', {})
        self.check_interval = self.clipboard_config.get('check_interval', 1)
        self.min_length = self.clipboard_config.get('min_length', 50)

        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.last_content = ""
        self.callback_queue = Queue()

        logger.info(f"剪贴板监听器初始化完成，检查间隔: {self.check_interval}s, 最小长度: {self.min_length}")

    def start(self, callback: Optional[Callable] = None):
        """
        启动剪贴板监听

        Args:
            callback: 检测到新内容时的回调函数
        """
        if not self.available:
            logger.error("剪贴板监听功能不可用")
            return False

        if self.running:
            logger.warning("剪贴板监听已在运行")
            return False

        self.running = True
        self.callback = callback

        # 初始化当前剪贴板内容
        try:
            self.last_content = pyperclip.paste()
        except Exception as e:
            logger.error(f"获取剪贴板内容失败: {e}")
            self.last_content = ""

        # 启动监听线程
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()

        logger.info("剪贴板监听已启动")
        return True

    def stop(self):
        """停止剪贴板监听"""
        if not self.running:
            return

        self.running = False

        if self.thread:
            self.thread.join(timeout=2)

        logger.info("剪贴板监听已停止")

    def _monitor_loop(self):
        """监听循环"""
        while self.running:
            try:
                current_content = pyperclip.paste()

                # 检查内容是否变化
                if current_content != self.last_content:
                    # 检查内容长度
                    if len(current_content) >= self.min_length:
                        logger.info(f"检测到新剪贴板内容，长度: {format_content_length(current_content)}")

                        # 将新内容放入队列
                        self.callback_queue.put({
                            'content': current_content,
                            'timestamp': time.time()
                        })

                        # 调用回调函数
                        if self.callback:
                            try:
                                self.callback(current_content)
                            except Exception as e:
                                logger.error(f"回调函数执行失败: {e}")

                    self.last_content = current_content

            except Exception as e:
                logger.error(f"剪贴板监听错误: {e}")

            # 等待下一次检查
            time.sleep(self.check_interval)

    def get_new_content(self, timeout: Optional[float] = None) -> Optional[dict]:
        """
        获取新内容（阻塞式）

        Args:
            timeout: 超时时间（秒），None 表示无限等待

        Returns:
            内容字典（包含 content 和 timestamp），超时返回 None
        """
        try:
            return self.callback_queue.get(timeout=timeout)
        except:
            return None

    def has_new_content(self) -> bool:
        """
        检查是否有新内容

        Returns:
            是否有新内容
        """
        return not self.callback_queue.empty()

    def clear_queue(self):
        """清空内容队列"""
        while not self.callback_queue.empty():
            self.callback_queue.get()

    def set_check_interval(self, interval: float):
        """
        设置检查间隔

        Args:
            interval: 检查间隔（秒）
        """
        self.check_interval = max(0.1, interval)
        logger.info(f"检查间隔已更新为: {self.check_interval}s")

    def set_min_length(self, length: int):
        """
        设置最小内容长度

        Args:
            length: 最小长度
        """
        self.min_length = max(0, length)
        logger.info(f"最小内容长度已更新为: {self.min_length}")

    def is_running(self) -> bool:
        """
        检查是否正在运行

        Returns:
            是否正在运行
        """
        return self.running

    def get_queue_size(self) -> int:
        """
        获取队列大小

        Returns:
            队列中的内容数量
        """
        return self.callback_queue.qsize()

    def test_clipboard(self) -> bool:
        """
        测试剪贴板访问

        Returns:
            是否可以访问剪贴板
        """
        if not self.available:
            return False

        try:
            pyperclip.paste()
            return True
        except Exception as e:
            logger.error(f"剪贴板访问测试失败: {e}")
            return False


# 全局剪贴板监听器实例
clipboard_monitor = ClipboardMonitor()
