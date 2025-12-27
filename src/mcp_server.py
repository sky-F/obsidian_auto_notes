"""
MCP Server 模块
实现 MCP 协议，提供笔记创建工具
"""

import logging
import asyncio
from typing import Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .config import config_manager
from .note_generator import NoteGenerator
from .obsidian_writer import ObsidianWriter
from .summary_manager import Summarizer

logger = logging.getLogger(__name__)

# 创建 MCP Server 实例
mcp_server = Server("obsidian-note-assistant")

# 初始化组件
note_generator = NoteGenerator()
obsidian_writer = ObsidianWriter()
summarizer = Summarizer()


@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    """
    列出可用的工具

    Returns:
        工具列表
    """
    return [
        Tool(
            name="create_obsidian_note",
            description="创建 Obsidian 笔记，支持自动生成摘要",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "笔记内容（必填）"
                    },
                    "title": {
                        "type": "string",
                        "description": "笔记标题（可选，默认自动生成）"
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "标签列表（可选）"
                    },
                    "folder": {
                        "type": "string",
                        "description": "目标文件夹（可选，默认为配置的默认文件夹）"
                    },
                    "generate_summary": {
                        "type": "boolean",
                        "description": "是否生成摘要（可选，默认为 true）"
                    }
                },
                "required": ["content"]
            }
        ),
        Tool(
            name="list_obsidian_notes",
            description="列出 Obsidian 仓库中的笔记",
            inputSchema={
                "type": "object",
                "properties": {
                    "folder": {
                        "type": "string",
                        "description": "文件夹路径（可选，默认列出所有笔记）"
                    }
                }
            }
        ),
        Tool(
            name="read_obsidian_note",
            description="读取 Obsidian 笔记内容",
            inputSchema={
                "type": "object",
                "properties": {
                    "note_path": {
                        "type": "string",
                        "description": "笔记路径（相对于仓库根目录，必填）"
                    }
                },
                "required": ["note_path"]
            }
        ),
        Tool(
            name="search_obsidian_notes",
            description="搜索 Obsidian 笔记",
            inputSchema={
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "搜索关键词（必填）"
                    }
                },
                "required": ["keyword"]
            }
        ),
        Tool(
            name="get_config",
            description="获取当前配置信息",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="set_vault_path",
            description="设置 Obsidian 仓库路径",
            inputSchema={
                "type": "object",
                "properties": {
                    "vault_path": {
                        "type": "string",
                        "description": "Obsidian 仓库路径（必填）"
                    }
                },
                "required": ["vault_path"]
            }
        )
    ]


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """
    调用工具

    Args:
        name: 工具名称
        arguments: 工具参数

    Returns:
        工具执行结果
    """
    try:
        if name == "create_obsidian_note":
            return await create_obsidian_note(arguments)
        elif name == "list_obsidian_notes":
            return await list_obsidian_notes(arguments)
        elif name == "read_obsidian_note":
            return await read_obsidian_note(arguments)
        elif name == "search_obsidian_notes":
            return await search_obsidian_notes(arguments)
        elif name == "get_config":
            return await get_config(arguments)
        elif name == "set_vault_path":
            return await set_vault_path(arguments)
        else:
            return [TextContent(
                type="text",
                text=f"未知工具: {name}"
            )]
    except Exception as e:
        logger.error(f"工具调用失败: {name}, 错误: {e}")
        return [TextContent(
            type="text",
            text=f"工具调用失败: {str(e)}"
        )]


async def create_obsidian_note(arguments: dict) -> list[TextContent]:
    """
    创建 Obsidian 笔记

    Args:
        arguments: 工具参数

    Returns:
        执行结果
    """
    content = arguments.get('content', '')
    title = arguments.get('title')
    tags = arguments.get('tags')
    folder = arguments.get('folder')
    generate_summary = arguments.get('generate_summary', True)

    if not content:
        return [TextContent(
            type="text",
            text="错误: content 参数不能为空"
        )]

    # 生成笔记
    note_info = note_generator.generate_note(
        content=content,
        title=title,
        tags=tags,
        source='mcp',
        folder=folder
    )

    if note_info['status'] != 'success':
        return [TextContent(
            type="text",
            text=f"笔记生成失败: {note_info.get('error', '未知错误')}"
        )]

    # 生成摘要
    if generate_summary:
        try:
            summary = summarizer.summarize(content)
            note_info['content'] = note_generator.update_note_summary(
                note_info['content'],
                summary
            )
        except Exception as e:
            logger.warning(f"摘要生成失败: {e}")

    # 写入 Obsidian
    write_result = obsidian_writer.write_note(
        content=note_info['content'],
        filename=note_info['filename'],
        folder=note_info['folder']
    )

    if write_result['status'] == 'success':
        result_text = f"""笔记创建成功！

标题: {note_info['title']}
文件名: {write_result['filename']}
路径: {write_result['note_path']}
标签: {', '.join(note_info['tags']) if note_info['tags'] else '无'}
来源: MCP
"""
        return [TextContent(type="text", text=result_text)]
    else:
        return [TextContent(
            type="text",
            text=f"笔记写入失败: {write_result.get('error', '未知错误')}"
        )]


async def list_obsidian_notes(arguments: dict) -> list[TextContent]:
    """
    列出 Obsidian 笔记

    Args:
        arguments: 工具参数

    Returns:
        笔记列表
    """
    folder = arguments.get('folder')
    notes = obsidian_writer.list_notes(folder)

    if not notes:
        return [TextContent(
            type="text",
            text="未找到笔记"
        )]

    result_text = f"找到 {len(notes)} 个笔记:\n\n"
    for note in notes:
        result_text += f"- {note}\n"

    return [TextContent(type="text", text=result_text)]


async def read_obsidian_note(arguments: dict) -> list[TextContent]:
    """
    读取 Obsidian 笔记

    Args:
        arguments: 工具参数

    Returns:
        笔记内容
    """
    note_path = arguments.get('note_path', '')

    if not note_path:
        return [TextContent(
            type="text",
            text="错误: note_path 参数不能为空"
        )]

    content = obsidian_writer.read_note(note_path)

    if content is None:
        return [TextContent(
            type="text",
            text=f"未找到笔记: {note_path}"
        )]

    return [TextContent(type="text", text=content)]


async def search_obsidian_notes(arguments: dict) -> list[TextContent]:
    """
    搜索 Obsidian 笔记

    Args:
        arguments: 工具参数

    Returns:
        搜索结果
    """
    keyword = arguments.get('keyword', '')

    if not keyword:
        return [TextContent(
            type="text",
            text="错误: keyword 参数不能为空"
        )]

    notes = obsidian_writer.search_notes(keyword)

    if not notes:
        return [TextContent(
            type="text",
            text=f"未找到包含 '{keyword}' 的笔记"
        )]

    result_text = f"找到 {len(notes)} 个匹配的笔记:\n\n"
    for note in notes:
        result_text += f"- {note}\n"

    return [TextContent(type="text", text=result_text)]


async def get_config(arguments: dict) -> list[TextContent]:
    """
    获取配置信息

    Args:
        arguments: 工具参数

    Returns:
        配置信息
    """
    vault_path = obsidian_writer.get_vault_path()
    default_folder = config_manager.get('obsidian.default_folder', 'AI对话')
    summary_method = config_manager.get('summary.method', 'hybrid')

    result_text = f"""当前配置:

Obsidian 仓库路径: {vault_path or '未配置'}
默认文件夹: {default_folder}
摘要方法: {summary_method}
"""

    return [TextContent(type="text", text=result_text)]


async def set_vault_path(arguments: dict) -> list[TextContent]:
    """
    设置 Obsidian 仓库路径

    Args:
        arguments: 工具参数

    Returns:
        执行结果
    """
    vault_path = arguments.get('vault_path', '')

    if not vault_path:
        return [TextContent(
            type="text",
            text="错误: vault_path 参数不能为空"
        )]

    obsidian_writer.set_vault_path(vault_path)

    if obsidian_writer.is_valid_vault():
        return [TextContent(
            type="text",
            text=f"Obsidian 仓库路径已设置: {vault_path}"
        )]
    else:
        return [TextContent(
            type="text",
            text=f"警告: 路径已设置，但可能不是有效的 Obsidian 仓库: {vault_path}"
        )]


async def run_mcp_server():
    """运行 MCP Server"""
    logger.info("MCP Server 启动中...")
    async with stdio_server() as (read_stream, write_stream):
        await mcp_server.run(
            read_stream,
            write_stream,
            mcp_server.create_initialization_options()
        )


def start_mcp_server():
    """启动 MCP Server（同步接口）"""
    asyncio.run(run_mcp_server())
