"""
Obsidian 智能笔记助手
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from .config import config_manager
from .note_generator import NoteGenerator
from .obsidian_writer import ObsidianWriter
from .summary_manager import Summarizer
from .clipboard_monitor import ClipboardMonitor
from .mcp_server import mcp_server

__all__ = [
    'config_manager',
    'NoteGenerator',
    'ObsidianWriter',
    'Summarizer',
    'ClipboardMonitor',
    'mcp_server'
]
