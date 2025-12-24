import pystray
from PIL import Image, ImageDraw
import threading
from config_gui import ConfigGUI
from clipboard_monitor import clipboard_monitor
from note_generator import note_generator
from logger import logger
from mcp_server import mcp_server

class TrayMenu:
    """
    系统托盘菜单类，负责显示系统托盘图标和菜单
    """
    
    def __init__(self):
        """
        初始化系统托盘菜单
        """
        self.icon = None
        self.is_running = False
        self.config_gui = None
        self.tray_thread = None
    
    def create_icon(self):
        """
        创建托盘图标
        
        Returns:
            PIL.Image: 图标图像
        """
        # 创建一个简单的图标
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), color=(30, 144, 255))
        draw = ImageDraw.Draw(image)
        
        # 绘制一个简单的笔记本图标
        # 笔记本封面
        draw.rectangle([10, 10, 54, 54], fill=(255, 255, 255), outline=(0, 0, 0), width=2)
        # 笔记本线条
        for i in range(5):
            y = 18 + i * 8
            draw.line([15, y, 49, y], fill=(192, 192, 192), width=1)
        # 笔记本标题
        draw.text((18, 12), "Obsidian", fill=(0, 0, 0), font_size=12)
        
        return image
    
    def setup_menu(self):
        """
        设置托盘菜单
        
        Returns:
            tuple: 菜单列表
        """
        return [
            pystray.MenuItem("配置", self.show_config),
            pystray.MenuItem("生成笔记", self.generate_note),
            pystray.MenuItem("启动监控", self.start_monitoring, enabled=self.is_monitoring_enabled),
            pystray.MenuItem("停止监控", self.stop_monitoring, enabled=self.is_monitoring_disabled),
            pystray.MenuItem("查看日志", self.show_log),
            pystray.MenuItem("退出", self.quit)
        ]
    
    def is_monitoring_enabled(self, item):
        """
        检查监控是否可以启用
        
        Args:
            item: 菜单项
            
        Returns:
            bool: 可以启用返回True，否则返回False
        """
        return not clipboard_monitor.is_monitoring
    
    def is_monitoring_disabled(self, item):
        """
        检查监控是否可以禁用
        
        Args:
            item: 菜单项
            
        Returns:
            bool: 可以禁用返回True，否则返回False
        """
        return clipboard_monitor.is_monitoring
    
    def show_config(self, icon, item):
        """
        显示配置界面
        
        Args:
            icon: 图标对象
            item: 菜单项
        """
        logger.info("显示配置界面")
        # 直接在主线程中运行配置界面
        try:
            self.config_gui = ConfigGUI()
            self.config_gui.run()
        except Exception as e:
            logger.error(f"运行配置界面失败: {e}")
    
    def start_monitoring(self, icon, item):
        """
        启动剪贴板监控
        
        Args:
            icon: 图标对象
            item: 菜单项
        """
        logger.info("启动监控")
        clipboard_monitor.start_monitoring()
        # 更新菜单
        self.update_menu()
    
    def stop_monitoring(self, icon, item):
        """
        停止剪贴板监控
        
        Args:
            icon: 图标对象
            item: 菜单项
        """
        logger.info("停止监控")
        clipboard_monitor.stop_monitoring()
        # 更新菜单
        self.update_menu()
    
    def show_log(self, icon, item):
        """
        查看日志
        
        Args:
            icon: 图标对象
            item: 菜单项
        """
        logger.info("查看日志")
        # 这里可以打开日志文件，使用系统默认的文本编辑器
        import os
        from config import config_manager
        log_file = config_manager.get('log_file_path')
        if os.path.exists(log_file):
            os.startfile(log_file)
        else:
            logger.error("日志文件不存在")
    
    def generate_note(self, icon, item):
        """
        从剪贴板生成笔记
        
        Args:
            icon: 图标对象
            item: 菜单项
        """
        logger.info("开始生成笔记")
        try:
            # 获取最新的剪贴板内容
            content = clipboard_monitor.get_latest_clipboard_content()
            if content:
                # 生成笔记
                file_path = note_generator.generate_clipboard_note(content)
                if file_path:
                    logger.info(f"笔记生成成功: {file_path}")
                else:
                    logger.error("笔记生成失败")
            else:
                logger.warning("剪贴板内容为空，无法生成笔记")
        except Exception as e:
            logger.error(f"生成笔记失败: {e}")
    
    def quit(self, icon, item):
        """
        退出程序
        
        Args:
            icon: 图标对象
            item: 菜单项
        """
        logger.info("退出程序")
        # 停止监控
        clipboard_monitor.stop_monitoring()
        # 停止MCP服务器
        mcp_server.stop()
        # 停止托盘图标
        icon.stop()
        # 设置退出标志
        self.is_running = False
    
    def update_menu(self):
        """
        更新菜单
        """
        if self.icon:
            self.icon.menu = pystray.Menu(*self.setup_menu())
    
    def start(self):
        """
        启动系统托盘菜单
        """
        if not self.is_running:
            self.is_running = True
            
            # 启动MCP服务器
            mcp_server.start()
            
            # 启动剪贴板监控
            clipboard_monitor.start_monitoring()
            
            # 启动托盘线程
            self.tray_thread = threading.Thread(target=self._run_tray, daemon=True)
            self.tray_thread.start()
            
            logger.info("系统托盘菜单已启动")
            return True
        return False
    
    def _run_tray(self):
        """
        运行系统托盘的线程函数
        """
        # 创建图标
        self.icon = pystray.Icon(
            "obsidian_auto_notes",
            self.create_icon(),
            "Obsidian自动生成笔记",
            pystray.Menu(*self.setup_menu())
        )
        
        # 运行托盘图标
        self.icon.run()
    
    def stop(self):
        """
        停止系统托盘菜单
        """
        if self.is_running:
            # 停止监控
            clipboard_monitor.stop_monitoring()
            # 停止MCP服务器
            mcp_server.stop()
            # 停止托盘图标
            if self.icon:
                self.icon.stop()
            # 设置退出标志
            self.is_running = False
            logger.info("系统托盘菜单已停止")
            return True
        return False
    
    def get_status(self):
        """
        获取托盘菜单状态
        
        Returns:
            dict: 状态信息
        """
        return {
            'is_running': self.is_running,
            'monitoring_status': '运行中' if clipboard_monitor.is_monitoring else '已停止',
            'mcp_server_status': '运行中' if mcp_server.is_running else '已停止'
        }

# 全局托盘菜单实例
tray_menu = TrayMenu()