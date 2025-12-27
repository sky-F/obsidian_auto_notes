"""
摘要生成主模块
统一管理离线和 AI 摘要生成
"""

import logging
from typing import Optional

from .config import config_manager
from .summarizer.offline import OfflineSummarizer
from .summarizer.ai import AISummarizer

logger = logging.getLogger(__name__)


class Summarizer:
    """摘要生成器类"""

    def __init__(self):
        """初始化摘要生成器"""
        self.summary_config = config_manager.get_summary_config()
        self.method = self.summary_config.get('method', 'hybrid')

        # 初始化离线摘要器
        offline_config = self.summary_config.get('offline', {})
        self.offline_summarizer = OfflineSummarizer(
            algorithm=offline_config.get('algorithm', 'textrank')
        )

        # 初始化 AI 摘要器
        ai_config = self.summary_config.get('ai', {})
        self.ai_summarizer = AISummarizer(
            provider=ai_config.get('provider', 'openai'),
            api_key=ai_config.get('api_key', ''),
            model=ai_config.get('model', 'gpt-3.5-turbo'),
            base_url=ai_config.get('base_url')
        )

        logger.info(f"摘要生成器初始化完成，模式: {self.method}")

    def summarize(
        self,
        content: str,
        max_length: Optional[int] = None,
        num_points: Optional[int] = None
    ) -> str:
        """
        生成摘要

        Args:
            content: 原始内容
            max_length: 摘要最大长度
            num_points: 关键点数量

        Returns:
            摘要文本
        """
        if not content or not content.strip():
            return "无内容"

        # 使用配置值或默认值
        max_length = max_length or self.summary_config.get('ai', {}).get('max_length', 200)
        num_points = num_points or 3

        # 根据方法选择摘要方式
        if self.method == 'offline':
            return self._offline_summarize(content, max_length, num_points)
        elif self.method == 'ai':
            return self._ai_summarize(content, max_length, num_points)
        elif self.method == 'hybrid':
            return self._hybrid_summarize(content, max_length, num_points)
        else:
            logger.warning(f"未知的摘要方法: {self.method}，使用离线摘要")
            return self._offline_summarize(content, max_length, num_points)

    def _offline_summarize(
        self,
        content: str,
        max_length: int,
        num_points: int
    ) -> str:
        """
        使用离线算法生成摘要

        Args:
            content: 内容
            max_length: 最大长度
            num_points: 关键点数量

        Returns:
            摘要文本
        """
        try:
            summary = self.offline_summarizer.summarize(content, max_length, num_points)
            logger.info("离线摘要生成成功")
            return summary
        except Exception as e:
            logger.error(f"离线摘要生成失败: {e}")
            return "摘要生成失败"

    def _ai_summarize(
        self,
        content: str,
        max_length: int,
        num_points: int
    ) -> str:
        """
        使用 AI 生成摘要

        Args:
            content: 内容
            max_length: 最大长度
            num_points: 关键点数量

        Returns:
            摘要文本
        """
        if not self.ai_summarizer.is_available():
            logger.warning("AI 服务不可用，回退到离线摘要")
            return self._offline_summarize(content, max_length, num_points)

        try:
            summary = self.ai_summarizer.summarize(content, max_length, num_points)
            logger.info("AI 摘要生成成功")
            return summary
        except Exception as e:
            logger.error(f"AI 摘要生成失败: {e}，回退到离线摘要")
            return self._offline_summarize(content, max_length, num_points)

    def _hybrid_summarize(
        self,
        content: str,
        max_length: int,
        num_points: int
    ) -> str:
        """
        使用混合模式生成摘要

        Args:
            content: 内容
            max_length: 最大长度
            num_points: 关键点数量

        Returns:
            摘要文本
        """
        # 优先尝试 AI 摘要
        if self.ai_summarizer.is_available():
            try:
                summary = self.ai_summarizer.summarize(content, max_length, num_points)
                logger.info("混合模式：使用 AI 摘要")
                return summary
            except Exception as e:
                logger.warning(f"AI 摘要失败，回退到离线摘要: {e}")

        # 回退到离线摘要
        try:
            summary = self.offline_summarizer.summarize(content, max_length, num_points)
            logger.info("混合模式：使用离线摘要")
            return summary
        except Exception as e:
            logger.error(f"离线摘要生成失败: {e}")
            return "摘要生成失败"

    def extract_key_points(
        self,
        content: str,
        num_points: Optional[int] = None
    ) -> list:
        """
        提取关键点

        Args:
            content: 内容
            num_points: 关键点数量

        Returns:
            关键点列表
        """
        num_points = num_points or 3

        if self.ai_summarizer.is_available():
            try:
                return self.ai_summarizer.extract_key_points(content, num_points)
            except Exception as e:
                logger.warning(f"AI 关键点提取失败，回退到离线: {e}")

        return self.offline_summarizer.extract_key_points(content, num_points)

    def extract_keywords(
        self,
        content: str,
        num_keywords: Optional[int] = None
    ) -> list:
        """
        提取关键词

        Args:
            content: 内容
            num_keywords: 关键词数量

        Returns:
            关键词列表
        """
        num_keywords = num_keywords or 10

        if self.ai_summarizer.is_available():
            try:
                return self.ai_summarizer.extract_keywords(content, num_keywords)
            except Exception as e:
                logger.warning(f"AI 关键词提取失败，回退到离线: {e}")

        return self.offline_summarizer.extract_keywords(content, num_keywords)

    def is_ai_available(self) -> bool:
        """
        检查 AI 服务是否可用

        Returns:
            是否可用
        """
        return self.ai_summarizer.is_available()

    def test_ai_connection(self) -> bool:
        """
        测试 AI 连接

        Returns:
            是否连接成功
        """
        return self.ai_summarizer.test_connection()

    def set_method(self, method: str):
        """
        设置摘要方法

        Args:
            method: 摘要方法（offline/ai/hybrid）
        """
        if method in ['offline', 'ai', 'hybrid']:
            self.method = method
            logger.info(f"摘要方法已更新为: {method}")
        else:
            logger.warning(f"无效的摘要方法: {method}")


# 全局摘要生成器实例
summarizer = Summarizer()
