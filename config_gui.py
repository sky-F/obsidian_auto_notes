import tkinter as tk
from tkinter import ttk, filedialog
from config import config_manager
from logger import logger
from clipboard_monitor import clipboard_monitor
from mcp_server import mcp_server
from storage_manager import storage_manager

class ConfigGUI:
    """
    配置界面类，负责显示和修改配置
    """
    
    def __init__(self, root=None):
        """
        初始化配置界面
        
        Args:
            root: 父窗口，如果为None则创建新窗口
        """
        if root:
            self.root = tk.Toplevel(root)
        else:
            self.root = tk.Tk()
        
        self.root.title("Obsidian自动生成笔记 - 配置")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # 居中显示窗口
        self.center_window()
        
        # 配置项
        self.config_vars = {}
        
        # 创建界面
        self.create_widgets()
        
        # 加载配置
        self.load_config()
    
    def center_window(self):
        """
        居中显示窗口
        """
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def create_widgets(self):
        """
        创建界面控件
        """
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建滚动条
        scrollbar = ttk.Scrollbar(main_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建画布
        canvas = tk.Canvas(main_frame, yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=canvas.yview)
        
        # 创建内容框架
        content_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=content_frame, anchor=tk.NW)
        
        def on_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        content_frame.bind("<Configure>", on_configure)
        
        # Obsidian配置
        obsidian_frame = ttk.LabelFrame(content_frame, text="Obsidian配置", padding="10")
        obsidian_frame.pack(fill=tk.X, pady=5)
        
        # Obsidian Vault路径
        self.create_path_entry(obsidian_frame, "Obsidian Vault路径", "obsidian_vault_path")
        
        # Trae会话记录文件夹
        self.create_path_entry(obsidian_frame, "Trae会话记录文件夹", "trae_session_folder")
        
        # 监控配置
        monitor_frame = ttk.LabelFrame(content_frame, text="监控配置", padding="10")
        monitor_frame.pack(fill=tk.X, pady=5)
        
        # 监控间隔
        self.create_entry(monitor_frame, "监控间隔（秒）", "monitor_interval", 5)
        
        # 日志配置
        log_frame = ttk.LabelFrame(content_frame, text="日志配置", padding="10")
        log_frame.pack(fill=tk.X, pady=5)
        
        # 日志级别
        self.create_combobox(log_frame, "日志级别", "log_level", ["DEBUG", "INFO", "WARNING", "ERROR"])
        
        # 日志文件路径
        self.create_path_entry(log_frame, "日志文件路径", "log_file_path")
        
        # MCP服务器配置
        mcp_frame = ttk.LabelFrame(content_frame, text="MCP服务器配置", padding="10")
        mcp_frame.pack(fill=tk.X, pady=5)
        
        # MCP服务器模式
        self.create_combobox(mcp_frame, "MCP服务器模式", "mcp_server_mode", ["http", "stdio"])
        
        # MCP服务器主机
        self.create_entry(mcp_frame, "MCP Server 主机", "mcp_server_host", 10)
        
        # MCP服务器端口
        self.create_entry(mcp_frame, "MCP Server 端口", "mcp_server_port", 5)
        
        # 按钮框架
        button_frame = ttk.Frame(content_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # 保存按钮
        save_button = ttk.Button(button_frame, text="保存", command=self.save_config)
        save_button.pack(side=tk.RIGHT, padx=5)
        
        # 取消按钮
        cancel_button = ttk.Button(button_frame, text="取消", command=self.cancel)
        cancel_button.pack(side=tk.RIGHT)
    
    def create_entry(self, parent, label_text, config_key, width=50):
        """
        创建标签和输入框
        
        Args:
            parent: 父控件
            label_text: 标签文本
            config_key: 配置键名
            width: 输入框宽度
        """
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=3)
        
        label = ttk.Label(frame, text=label_text, width=20, anchor=tk.W)
        label.pack(side=tk.LEFT, padx=5)
        
        var = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=var, width=width)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.config_vars[config_key] = var
    
    def create_combobox(self, parent, label_text, config_key, values):
        """
        创建标签和下拉框
        
        Args:
            parent: 父控件
            label_text: 标签文本
            config_key: 配置键名
            values: 下拉框选项
        """
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=3)
        
        label = ttk.Label(frame, text=label_text, width=20, anchor=tk.W)
        label.pack(side=tk.LEFT, padx=5)
        
        var = tk.StringVar()
        combobox = ttk.Combobox(frame, textvariable=var, values=values, width=15)
        combobox.pack(side=tk.LEFT, padx=5)
        
        self.config_vars[config_key] = var
    
    def create_path_entry(self, parent, label_text, config_key):
        """
        创建路径输入框和浏览按钮
        
        Args:
            parent: 父控件
            label_text: 标签文本
            config_key: 配置键名
        """
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=3)
        
        label = ttk.Label(frame, text=label_text, width=20, anchor=tk.W)
        label.pack(side=tk.LEFT, padx=5)
        
        var = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=var)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        browse_button = ttk.Button(frame, text="浏览", command=lambda: self.browse_folder(config_key))
        browse_button.pack(side=tk.LEFT, padx=5)
        
        self.config_vars[config_key] = var
    
    def browse_folder(self, config_key):
        """
        浏览文件夹
        
        Args:
            config_key: 配置键名
        """
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.config_vars[config_key].set(folder_path)
    
    def load_config(self):
        """
        加载配置到界面
        """
        for key, var in self.config_vars.items():
            value = config_manager.get(key)
            var.set(str(value))
    
    def save_config(self):
        """
        保存配置
        """
        try:
            # 更新配置
            for key, var in self.config_vars.items():
                value = var.get()
                # 转换为正确的类型
                if key == 'monitor_interval' or key == 'mcp_server_port':
                    # 转换为整数
                    try:
                        value = int(value)
                    except ValueError:
                        value = 5 if key == 'monitor_interval' else 8000
                config_manager.set(key, value)
            
            # 更新各个模块的配置
            logger.update_config()
            clipboard_monitor.update_config()
            mcp_server.update_config()
            storage_manager.update_config()
            
            logger.info("配置已保存")
            
            # 显示保存成功提示
            self.show_info("配置已保存")
        except Exception as e:
            logger.error(f"保存配置失败: {e}")
            self.show_error(f"保存配置失败: {str(e)}")
    
    def cancel(self):
        """
        取消配置修改
        """
        self.root.destroy()
    
    def show_info(self, message):
        """
        显示信息提示
        
        Args:
            message: 提示信息
        """
        info_window = tk.Toplevel(self.root)
        info_window.title("提示")
        info_window.geometry("300x100")
        info_window.resizable(False, False)
        
        # 居中显示
        info_window.update_idletasks()
        width = info_window.winfo_width()
        height = info_window.winfo_height()
        x = (info_window.winfo_screenwidth() // 2) - (width // 2)
        y = (info_window.winfo_screenheight() // 2) - (height // 2)
        info_window.geometry(f"{width}x{height}+{x}+{y}")
        
        label = ttk.Label(info_window, text=message)
        label.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ok_button = ttk.Button(info_window, text="确定", command=info_window.destroy)
        ok_button.pack(pady=5)
    
    def show_error(self, message):
        """
        显示错误提示
        
        Args:
            message: 错误信息
        """
        error_window = tk.Toplevel(self.root)
        error_window.title("错误")
        error_window.geometry("400x120")
        error_window.resizable(False, False)
        
        # 居中显示
        error_window.update_idletasks()
        width = error_window.winfo_width()
        height = error_window.winfo_height()
        x = (error_window.winfo_screenwidth() // 2) - (width // 2)
        y = (error_window.winfo_screenheight() // 2) - (height // 2)
        error_window.geometry(f"{width}x{height}+{x}+{y}")
        
        label = ttk.Label(error_window, text=message, wraplength=350)
        label.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ok_button = ttk.Button(error_window, text="确定", command=error_window.destroy)
        ok_button.pack(pady=5)
    
    def run(self):
        """
        运行配置界面
        """
        self.root.mainloop()
    
    def show(self):
        """
        显示配置界面
        """
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

# 测试配置界面
if __name__ == "__main__":
    config_gui = ConfigGUI()
    config_gui.run()