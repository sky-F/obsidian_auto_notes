"""
Obsidian 智能笔记助手 - 主程序入口
支持多种运行模式：MCP Server、剪贴板监听、混合模式、手动模式
"""

import sys
import argparse
import logging
from pathlib import Path

# 添加 src 目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent))

from src.config import config_manager
from src.note_generator import NoteGenerator
from src.obsidian_writer import ObsidianWriter
from src.summary_manager import Summarizer
from src.clipboard_monitor import ClipboardMonitor
from src.mcp_server import start_mcp_server
from src.utils import setup_logging, format_content_length
from ui import run_tray_app

logger = logging.getLogger(__name__)


class ObsidianNoteAssistant:
    """Obsidian 笔记助手主类"""

    def __init__(self, mode: str = 'hybrid'):
        """
        初始化笔记助手

        Args:
            mode: 运行模式（mcp/clipboard/hybrid/manual）
        """
        self.mode = mode
        self.note_generator = NoteGenerator()
        self.obsidian_writer = ObsidianWriter()
        self.summarizer = Summarizer()
        self.clipboard_monitor = ClipboardMonitor()

        logger.info(f"Obsidian 笔记助手初始化完成，运行模式: {mode}")

    def run(self):
        """运行笔记助手"""
        if self.mode == 'mcp':
            self._run_mcp_mode()
        elif self.mode == 'clipboard':
            self._run_clipboard_mode()
        elif self.mode == 'hybrid':
            self._run_hybrid_mode()
        elif self.mode == 'tray':
            self._run_tray_mode()
        elif self.mode == 'manual':
            self._run_manual_mode()
        else:
            logger.error(f"未知的运行模式: {self.mode}")
            sys.exit(1)

    def _run_mcp_mode(self):
        """运行 MCP Server 模式"""
        logger.info("启动 MCP Server 模式...")
        try:
            start_mcp_server()
        except KeyboardInterrupt:
            logger.info("MCP Server 已停止")
        except Exception as e:
            logger.error(f"MCP Server 运行错误: {e}")
            sys.exit(1)

    def _run_clipboard_mode(self):
        """运行剪贴板监听模式"""
        logger.info("启动剪贴板监听模式...")

        if not self.clipboard_monitor.available:
            logger.error("剪贴板监听功能不可用")
            sys.exit(1)

        # 定义回调函数
        def on_new_content(content: str):
            """检测到新内容时的回调"""
            logger.info(f"检测到新内容: {format_content_length(content)}")
            self._process_content(content, source='clipboard')

        # 启动监听
        if not self.clipboard_monitor.start(on_new_content):
            logger.error("启动剪贴板监听失败")
            sys.exit(1)

        try:
            logger.info("剪贴板监听已启动，按 Ctrl+C 停止...")
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("用户中断，停止剪贴板监听...")
        finally:
            self.clipboard_monitor.stop()

    def _run_hybrid_mode(self):
        """运行混合模式（同时支持 MCP Server 和剪贴板监听）"""
        logger.info("启动混合模式...")

        import threading

        # 启动剪贴板监听线程
        if self.clipboard_monitor.available:
            def on_new_content(content: str):
                logger.info(f"检测到新内容: {format_content_length(content)}")
                self._process_content(content, source='clipboard')

            if self.clipboard_monitor.start(on_new_content):
                logger.info("剪贴板监听已启动（后台运行）")
            else:
                logger.warning("剪贴板监听启动失败，仅运行 MCP Server")
        else:
            logger.warning("剪贴板监听功能不可用，仅运行 MCP Server")

        # 启动 MCP Server（主线程）
        try:
            logger.info("MCP Server 启动中...")
            start_mcp_server()
        except KeyboardInterrupt:
            logger.info("用户中断，停止服务...")
        except Exception as e:
            logger.error(f"服务运行错误: {e}")
        finally:
            self.clipboard_monitor.stop()

    def _run_tray_mode(self):
        """运行托盘模式"""
        logger.info("启动托盘模式...")
        try:
            run_tray_app()
        except Exception as e:
            logger.error(f"托盘应用运行错误: {e}")
            sys.exit(1)

    def _run_manual_mode(self):
        """运行手动模式"""
        logger.info("启动手动模式...")

        print("\n=== Obsidian 智能笔记助手 - 手动模式 ===\n")

        while True:
            try:
                print("请选择操作:")
                print("1. 创建笔记")
                print("2. 列出笔记")
                print("3. 读取笔记")
                print("4. 搜索笔记")
                print("5. 测试 AI 连接")
                print("6. 设置仓库路径")
                print("0. 退出")

                choice = input("\n请输入选项 (0-6): ").strip()

                if choice == '0':
                    print("再见！")
                    break
                elif choice == '1':
                    self._manual_create_note()
                elif choice == '2':
                    self._manual_list_notes()
                elif choice == '3':
                    self._manual_read_note()
                elif choice == '4':
                    self._manual_search_notes()
                elif choice == '5':
                    self._manual_test_ai()
                elif choice == '6':
                    self._manual_set_vault_path()
                else:
                    print("无效选项，请重新输入\n")

            except KeyboardInterrupt:
                print("\n\n再见！")
                break
            except Exception as e:
                logger.error(f"操作错误: {e}")
                print(f"错误: {e}\n")

    def _process_content(self, content: str, source: str = 'manual'):
        """
        处理内容并创建笔记

        Args:
            content: 内容
            source: 来源
        """
        try:
            # 生成笔记
            note_info = self.note_generator.generate_note(
                content=content,
                source=source
            )

            if note_info['status'] != 'success':
                logger.error(f"笔记生成失败: {note_info.get('error')}")
                return

            # 生成摘要
            try:
                summary = self.summarizer.summarize(content)
                note_info['content'] = self.note_generator.update_note_summary(
                    note_info['content'],
                    summary
                )
                logger.info("摘要生成成功")
            except Exception as e:
                logger.warning(f"摘要生成失败: {e}")

            # 写入 Obsidian
            write_result = self.obsidian_writer.write_note(
                content=note_info['content'],
                filename=note_info['filename'],
                folder=note_info['folder']
            )

            if write_result['status'] == 'success':
                logger.info(f"笔记创建成功: {write_result['note_path']}")
            else:
                logger.error(f"笔记写入失败: {write_result.get('error')}")

        except Exception as e:
            logger.error(f"处理内容失败: {e}")

    def _manual_create_note(self):
        """手动创建笔记"""
        print("\n--- 创建笔记 ---")
        content = input("请输入笔记内容（输入空行结束）:\n")

        lines = []
        while True:
            line = input()
            if line == '':
                break
            lines.append(line)

        content = '\n'.join(lines)

        if not content.strip():
            print("内容不能为空\n")
            return

        self._process_content(content, source='manual')
        print("笔记创建完成\n")

    def _manual_list_notes(self):
        """手动列出笔记"""
        print("\n--- 列出笔记 ---")
        folder = input("请输入文件夹路径（留空列出所有）: ").strip() or None

        notes = self.obsidian_writer.list_notes(folder)

        if not notes:
            print("未找到笔记\n")
            return

        print(f"\n找到 {len(notes)} 个笔记:")
        for note in notes:
            print(f"  - {note}")
        print()

    def _manual_read_note(self):
        """手动读取笔记"""
        print("\n--- 读取笔记 ---")
        note_path = input("请输入笔记路径: ").strip()

        if not note_path:
            print("路径不能为空\n")
            return

        content = self.obsidian_writer.read_note(note_path)

        if content is None:
            print(f"未找到笔记: {note_path}\n")
            return

        print(f"\n--- {note_path} ---")
        print(content)
        print()

    def _manual_search_notes(self):
        """手动搜索笔记"""
        print("\n--- 搜索笔记 ---")
        keyword = input("请输入搜索关键词: ").strip()

        if not keyword:
            print("关键词不能为空\n")
            return

        notes = self.obsidian_writer.search_notes(keyword)

        if not notes:
            print(f"未找到包含 '{keyword}' 的笔记\n")
            return

        print(f"\n找到 {len(notes)} 个匹配的笔记:")
        for note in notes:
            print(f"  - {note}")
        print()

    def _manual_test_ai(self):
        """手动测试 AI 连接"""
        print("\n--- 测试 AI 连接 ---")
        if self.summarizer.is_ai_available():
            result = self.summarizer.test_ai_connection()
            if result:
                print("AI 连接测试成功\n")
            else:
                print("AI 连接测试失败\n")
        else:
            print("AI 服务不可用，请检查配置\n")

    def _manual_set_vault_path(self):
        """手动设置仓库路径"""
        print("\n--- 设置仓库路径 ---")
        vault_path = input("请输入 Obsidian 仓库路径: ").strip()

        if not vault_path:
            print("路径不能为空\n")
            return

        self.obsidian_writer.set_vault_path(vault_path)

        if self.obsidian_writer.is_valid_vault():
            print(f"仓库路径设置成功: {vault_path}\n")
        else:
            print(f"警告: 路径已设置，但可能不是有效的 Obsidian 仓库\n")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='Obsidian 智能笔记助手',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
运行模式:
  mcp        MCP Server 模式，等待 MCP Client 调用
  clipboard  剪贴板监听模式，实时检测剪贴板变化
  hybrid     混合模式，同时支持 MCP Server 和剪贴板监听（默认）
  tray       托盘模式，提供 Windows 系统托盘界面
  manual     手动模式，提供交互式命令行界面

示例:
  python main.py                    # 使用默认混合模式
  python main.py --mode mcp         # MCP Server 模式
  python main.py --mode clipboard    # 剪贴板监听模式
  python main.py --mode tray         # 托盘模式（推荐）
  python main.py --mode manual       # 手动模式
  python main.py --vault-path "D:/Obsidian/MyVault"  # 指定仓库路径
        """
    )

    parser.add_argument(
        '--mode',
        choices=['mcp', 'clipboard', 'hybrid', 'tray', 'manual'],
        default='hybrid',
        help='运行模式（默认: hybrid）'
    )

    parser.add_argument(
        '--vault-path',
        help='Obsidian 仓库路径'
    )

    parser.add_argument(
        '--config',
        help='配置文件路径'
    )

    args = parser.parse_args()

    # 设置日志
    log_config = config_manager.get_logging_config()
    log_file = log_config.get('file', './logs/app.log')
    log_level = log_config.get('level', 'INFO')
    setup_logging(log_file, log_level)

    # 设置仓库路径
    if args.vault_path:
        config_manager.set('obsidian.vault_path', args.vault_path)

    # 创建并运行笔记助手
    try:
        assistant = ObsidianNoteAssistant(mode=args.mode)
        assistant.run()
    except Exception as e:
        logger.error(f"程序运行错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
