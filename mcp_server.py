import threading
import anyio
from mcp.server import FastMCP
from mcp.types import Tool
from config import config_manager
from note_generator import note_generator
from utils import utils
from logger import logger

class MCPServer:
    """
    MCP服务器类，负责处理AI发送的"保存笔记"请求
    """
    
    def __init__(self):
        """
        初始化MCP服务器
        """
        self.is_running = False
        self.server_thread = None
        self.mode = config_manager.get('mcp_server_mode', 'http')  # http 或 stdio
        self.host = config_manager.get('mcp_server_host', 'localhost')
        self.port = config_manager.get('mcp_server_port', 8000)
    
    def start(self):
        """
        启动MCP服务器
        """
        if not self.is_running:
            try:
                # 启动服务器线程
                self.server_thread = threading.Thread(target=self._run_server, daemon=True)
                self.server_thread.start()
                
                self.is_running = True
                logger.info(f"MCP服务器已启动，监听地址: {self.host}:{self.port}")
                return True
            except Exception as e:
                logger.error(f"启动MCP服务器失败: {e}")
                return False
        return False
    
    def stop(self):
        """
        停止MCP服务器
        """
        self.is_running = False
        if self.server_thread:
            # 等待线程结束
            self.server_thread.join(timeout=1)
        logger.info("MCP服务器已停止")
        return True
    
    def _run_server(self):
        """
        运行MCP服务器的线程函数
        """
        try:
            # 使用anyio运行异步服务器
            anyio.run(self._async_run_server)
        except Exception as e:
            logger.error(f"MCP服务器运行出错: {e}")
            self.is_running = False
    
    async def _async_run_server(self):
        """
        异步运行MCP服务器
        """
        # 根据模式创建FastMCP实例
        if self.mode == 'stdio':
            # stdio模式不需要host和port参数
            mcp_server = FastMCP(
                name="Obsidian自动生成笔记",
                instructions="这是一个用于自动保存笔记到Obsidian的MCP服务器"
            )
        else:
            # http模式需要host和port参数
            mcp_server = FastMCP(
                name="Obsidian自动生成笔记",
                instructions="这是一个用于自动保存笔记到Obsidian的MCP服务器",
                host=self.host,
                port=self.port
            )
        
        # 定义保存笔记工具
        @mcp_server.tool()
        async def save_note(content: str, title: str = None):
            """
            保存笔记到Obsidian
            
            Args:
                content: 笔记内容
                title: 笔记标题（可选）
                
            Returns:
                dict: 响应结果
            """
            return self.handle_save_note(content, title)
        
        # 根据模式选择运行方式
        try:
            if self.mode == 'stdio':
                logger.info("启动STDIO MCP服务器")
                # 运行stdio模式的MCP服务器
                await mcp_server.run_stdio_async()
            else:
                logger.info(f"启动HTTP MCP服务器，监听 {self.host}:{self.port}")
                # 运行streamable HTTP服务器
                await mcp_server.run_streamable_http_async()
        except Exception as e:
            logger.error(f"启动MCP服务器失败: {e}")
            raise
    
    def handle_save_note(self, content, title=None):
        """
        处理"保存笔记"请求 - 保留完整格式并生成核心摘要
        
        Args:
            content: 笔记内容
            title: 笔记标题（可选）
            
        Returns:
            dict: 响应结果
        """
        try:
            logger.info("收到保存笔记请求")
            
            if not content:
                logger.error("请求中未包含笔记内容")
                return {'status': 'error', 'message': '未包含笔记内容'}
            
            # 提取AI工具名称
            ai_tool_name = utils.extract_ai_tool_name(content)
            
            # 生成保留完整格式的AI笔记（包含核心摘要）
            file_path = note_generator.generate_ai_note_with_full_content(content, title=title, ai_tool_name=ai_tool_name)
            
            if file_path:
                logger.info(f"笔记已保存: {file_path}")
                return {'status': 'success', 'message': '笔记保存成功', 'file_path': file_path}
            else:
                logger.error("笔记保存失败")
                return {'status': 'error', 'message': '笔记保存失败'}
        except Exception as e:
            logger.error(f"处理保存笔记请求出错: {e}")
            return {'status': 'error', 'message': f'处理请求时出错: {str(e)}'}
    
    def update_config(self):
        """
        更新MCP服务器配置
        """
        old_mode = self.mode
        old_host = self.host
        old_port = self.port
        
        self.mode = config_manager.get('mcp_server_mode', 'http')
        self.host = config_manager.get('mcp_server_host', 'localhost')
        self.port = config_manager.get('mcp_server_port', 8000)
        
        # 如果配置发生变化，重启服务器
        if (old_mode != self.mode or old_host != self.host or old_port != self.port) and self.is_running:
            self.stop()
            self.start()
    
    def get_status(self):
        """
        获取MCP服务器状态
        
        Returns:
            dict: 服务器状态
        """
        return {
            'is_running': self.is_running,
            'mode': self.mode,
            'host': self.host,
            'port': self.port
        }

# 全局MCP服务器实例
mcp_server = MCPServer()