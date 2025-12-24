from utils import utils
from summary_generator import summary_generator
from logger import logger

class NoteGenerator:
    """
    笔记生成类，负责将原始文本转换为Markdown格式的笔记
    """
    
    def __init__(self):
        """
        初始化笔记生成器
        """
        pass
    
    def generate_markdown_note(self, text, title=None, content_source='clipboard', ai_tool_name='default'):
        """
        生成Markdown格式的笔记
        
        Args:
            text: 原始文本
            title: 笔记标题，如果为None则自动生成
            content_source: 内容来源
            ai_tool_name: AI工具名称
            
        Returns:
            str: Markdown格式的笔记内容
        """
        try:
            # 去除多余的空行
            cleaned_text = utils.remove_extra_empty_lines(text)
            
            # 生成笔记标题
            if not title:
                note_title = utils.get_note_title(cleaned_text)
            else:
                note_title = title
            
            # 生成核心要点摘要
            summary = summary_generator.format_summary(cleaned_text)
            
            # 生成Markdown格式的笔记
            markdown_note = f"# {note_title}\n\n"
            markdown_note += f"**创建时间**: {utils.get_current_time()}\n"
            markdown_note += f"**内容来源**: {content_source}\n"
            if content_source == 'ai':
                markdown_note += f"**AI工具**: {ai_tool_name}\n"
            markdown_note += "\n---\n\n"
            markdown_note += f"{cleaned_text}{summary}"
            
            return markdown_note
        except Exception as e:
            logger.error(f"生成Markdown笔记失败: {e}")
            return text
    
    def generate_full_content_markdown_note(self, text, title=None, content_source='clipboard', ai_tool_name='default'):
        """
        生成保留完整格式的Markdown笔记 - 包含核心摘要章节
        
        Args:
            text: 原始文本
            title: 笔记标题，如果为None则自动生成
            content_source: 内容来源
            ai_tool_name: AI工具名称
            
        Returns:
            str: Markdown格式的完整笔记内容
        """
        try:
            # 保持原始文本格式不变
            original_text = text.strip()
            
            # 生成笔记标题
            if not title:
                note_title = utils.get_note_title(original_text)
            else:
                note_title = title
            
            # 生成核心要点摘要
            summary = summary_generator.format_summary(original_text)
            
            # 生成Markdown格式的笔记（保留完整格式）
            markdown_note = f"# {note_title}\n\n"
            markdown_note += f"**创建时间**: {utils.get_current_time()}\n"
            markdown_note += f"**内容来源**: {content_source}\n"
            if content_source == 'ai':
                markdown_note += f"**AI工具**: {ai_tool_name}\n"
            markdown_note += "\n---\n\n"
            
            # 添加核心摘要章节
            if summary:
                markdown_note += "## 核心摘要\n\n"
                markdown_note += f"{summary}\n\n"
                markdown_note += "---\n\n"
            
            # 添加完整内容章节
            markdown_note += "## 完整内容\n\n"
            markdown_note += f"{original_text}"
            
            return markdown_note
        except Exception as e:
            logger.error(f"生成完整内容Markdown笔记失败: {e}")
            return text
    
    def generate_note(self, text, title=None, content_source='clipboard', ai_tool_name='default'):
        """
        生成笔记并保存
        
        Args:
            text: 原始文本
            title: 笔记标题
            content_source: 内容来源
            ai_tool_name: AI工具名称
            
        Returns:
            str: 保存成功返回文件路径，失败返回None
        """
        try:
            # 生成Markdown笔记 - 使用完整格式保留方法
            markdown_note = self.generate_full_content_markdown_note(text, title, content_source, ai_tool_name)
            
            # 从其他模块导入storage_manager，避免循环导入
            from storage_manager import storage_manager
            
            # 保存笔记
            file_path = storage_manager.save_note(markdown_note, title, content_source, ai_tool_name)
            
            return file_path
        except Exception as e:
            logger.error(f"生成并保存笔记失败: {e}")
            return None
    
    def generate_clipboard_note(self, clipboard_text):
        """
        生成剪贴板内容的笔记
        
        Args:
            clipboard_text: 剪贴板文本
            
        Returns:
            str: 保存成功返回文件路径，失败返回None
        """
        return self.generate_note(clipboard_text, content_source='clipboard')
    
    def generate_ai_note(self, ai_text, ai_tool_name='default'):
        """
        生成AI对话的笔记
        
        Args:
            ai_text: AI对话文本
            ai_tool_name: AI工具名称
            
        Returns:
            str: 保存成功返回文件路径，失败返回None
        """
        return self.generate_note(ai_text, content_source='ai', ai_tool_name=ai_tool_name)
    
    def generate_ai_note_with_full_content(self, ai_text, title=None, ai_tool_name='default'):
        """
        生成AI对话的笔记 - 保留完整格式并添加核心摘要
        
        Args:
            ai_text: AI对话文本
            title: 笔记标题（可选）
            ai_tool_name: AI工具名称
            
        Returns:
            str: 保存成功返回文件路径，失败返回None
        """
        try:
            # 生成保留完整格式的Markdown笔记
            markdown_note = self.generate_full_content_markdown_note(ai_text, title, content_source='ai', ai_tool_name=ai_tool_name)
            
            # 从其他模块导入storage_manager，避免循环导入
            from storage_manager import storage_manager
            
            # 保存笔记
            file_path = storage_manager.save_note(markdown_note, title, content_source='ai', ai_tool_name=ai_tool_name)
            
            return file_path
        except Exception as e:
            logger.error(f"生成并保存完整内容笔记失败: {e}")
            return None
    
    def preview_note(self, text, title=None, content_source='clipboard', ai_tool_name='default'):
        """
        预览笔记内容，不保存
        
        Args:
            text: 原始文本
            title: 笔记标题
            content_source: 内容来源
            ai_tool_name: AI工具名称
            
        Returns:
            str: Markdown格式的笔记内容
        """
        return self.generate_markdown_note(text, title, content_source, ai_tool_name)

# 全局笔记生成实例
note_generator = NoteGenerator()