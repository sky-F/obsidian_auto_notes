from summa import summarizer
from logger import logger

class SummaryGenerator:
    """
    核心要点摘要生成类，负责从文本中提取核心要点
    """
    
    def __init__(self):
        """
        初始化摘要生成器
        """
        pass
    
    def generate_summary(self, text, ratio=0.2):
        """
        生成文本摘要
        
        Args:
            text: 原始文本
            ratio: 摘要占原始文本的比例，默认0.2（20%）
            
        Returns:
            str: 生成的摘要
        """
        try:
            # 检查文本长度
            if len(text) < 100:
                # 文本太短，直接返回原始文本
                return text
            
            # 使用summa生成摘要（summa主要支持英文，去掉language参数）
            summary = summarizer.summarize(text, ratio=ratio)
            
            # 如果生成的摘要为空，尝试调整ratio参数
            if not summary:
                summary = summarizer.summarize(text, ratio=0.3)
            
            # 如果还是为空，提取前200个字符
            if not summary:
                summary = text[:200] + '...'
            
            return summary
        except Exception as e:
            logger.error(f"生成摘要失败: {e}")
            # 异常情况下，提取前200个字符作为摘要
            return text[:200] + '...'
    
    def generate_key_points(self, text, max_points=5):
        """
        生成核心要点列表
        
        Args:
            text: 原始文本
            max_points: 最大要点数量，默认5个
            
        Returns:
            list: 核心要点列表
        """
        try:
            # 生成摘要
            summary = self.generate_summary(text, ratio=0.3)
            
            # 将摘要分割成句子
            sentences = summary.split('。')
            
            # 过滤空句子
            sentences = [s.strip() for s in sentences if s.strip()]
            
            # 限制要点数量
            key_points = sentences[:max_points]
            
            # 确保每个要点以句号结尾
            key_points = [f"{point}。" if not point.endswith('。') else point for point in key_points]
            
            return key_points
        except Exception as e:
            logger.error(f"生成核心要点失败: {e}")
            return []
    
    def format_summary(self, text):
        """
        格式化摘要，生成Markdown格式的核心要点摘要
        
        Args:
            text: 原始文本
            
        Returns:
            str: 格式化后的摘要
        """
        # 生成核心要点
        key_points = self.generate_key_points(text)
        
        # 如果没有生成核心要点，使用默认摘要
        if not key_points:
            summary = self.generate_summary(text)
            formatted_summary = f"\n\n## 核心要点摘要\n\n{summary}"
        else:
            # 格式化核心要点为Markdown列表
            formatted_points = '\n'.join([f"- {point}" for point in key_points])
            formatted_summary = f"\n\n## 核心要点摘要\n\n{formatted_points}"
        
        return formatted_summary
    
    def generate_detailed_summary(self, text):
        """
        生成详细摘要，包含摘要和核心要点
        
        Args:
            text: 原始文本
            
        Returns:
            str: 详细摘要
        """
        try:
            # 生成摘要
            summary = self.generate_summary(text)
            
            # 生成核心要点
            key_points = self.generate_key_points(text)
            
            # 格式化详细摘要
            detailed_summary = f"\n\n## 核心要点摘要\n\n### 摘要\n{summary}\n\n### 核心要点\n"
            detailed_summary += '\n'.join([f"- {point}" for point in key_points])
            
            return detailed_summary
        except Exception as e:
            logger.error(f"生成详细摘要失败: {e}")
            # 异常情况下，返回简单摘要
            return self.format_summary(text)

# 全局摘要生成实例
summary_generator = SummaryGenerator()