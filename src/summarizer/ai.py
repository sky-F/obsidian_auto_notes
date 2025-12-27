"""
AI 摘要模块
使用 AI 接口生成内容摘要
"""

import logging
from typing import Optional
import os

logger = logging.getLogger(__name__)


class AISummarizer:
    """AI 摘要生成器类"""

    def __init__(
        self,
        provider: str = 'openai',
        api_key: Optional[str] = None,
        model: str = 'gpt-3.5-turbo',
        base_url: Optional[str] = None
    ):
        """
        初始化 AI 摘要生成器

        Args:
            provider: AI 服务提供商（openai/azure/custom）
            api_key: API 密钥
            model: 模型名称
            base_url: 自定义 API 端点
        """
        self.provider = provider
        self.api_key = api_key or os.getenv('OPENAI_API_KEY', '')
        self.model = model
        self.base_url = base_url
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        """初始化 AI 客户端"""
        try:
            if self.provider == 'openai':
                from openai import OpenAI
                self.client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.base_url
                )
                logger.info(f"OpenAI 客户端初始化成功，模型: {self.model}")
            else:
                logger.warning(f"不支持的 AI 提供商: {self.provider}")
        except ImportError:
            logger.error("未安装 openai 库，请运行: pip install openai")
        except Exception as e:
            logger.error(f"AI 客户端初始化失败: {e}")

    def summarize(
        self,
        content: str,
        max_length: int = 200,
        num_points: int = 3,
        language: str = 'zh'
    ) -> str:
        """
        使用 AI 生成摘要

        Args:
            content: 原始内容
            max_length: 摘要最大长度
            num_points: 关键点数量
            language: 语言（zh/en）

        Returns:
            摘要文本
        """
        if not content or not content.strip():
            return "无内容"

        if not self.client:
            logger.warning("AI 客户端未初始化，返回空摘要")
            return "AI 摘要服务不可用"

        try:
            # 限制输入长度
            if len(content) > 4000:
                content = content[:4000]

            # 构建提示词
            prompt = self._build_prompt(content, max_length, num_points, language)

            # 调用 AI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的摘要助手，擅长提取关键信息和要点。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=500
            )

            summary = response.choices[0].message.content.strip()
            logger.info(f"AI 摘要生成成功，长度: {len(summary)}")
            return summary

        except Exception as e:
            logger.error(f"AI 摘要生成失败: {e}")
            return f"AI 摘要生成失败: {str(e)}"

    def _build_prompt(
        self,
        content: str,
        max_length: int,
        num_points: int,
        language: str
    ) -> str:
        """
        构建提示词

        Args:
            content: 内容
            max_length: 最大长度
            num_points: 关键点数量
            language: 语言

        Returns:
            提示词
        """
        if language == 'zh':
            return f"""请为以下内容生成摘要，要求：
1. 提取 {num_points} 个关键要点，每个要点用 "- " 开头
2. 摘要总长度不超过 {max_length} 字
3. 保持简洁明了，突出核心信息

内容：
{content}

请直接输出摘要，不要包含其他说明。"""
        else:
            return f"""Please generate a summary for the following content with these requirements:
1. Extract {num_points} key points, each starting with "- "
2. Total summary length should not exceed {max_length} characters
3. Keep it concise and highlight core information

Content:
{content}

Please output the summary directly without additional explanations."""

    def extract_key_points(
        self,
        content: str,
        num_points: int = 5
    ) -> list:
        """
        提取关键点

        Args:
            content: 内容
            num_points: 关键点数量

        Returns:
            关键点列表
        """
        summary = self.summarize(content, num_points=num_points)
        points = []
        for line in summary.split('\n'):
            line = line.strip()
            if line.startswith('-'):
                points.append(line[1:].strip())
            elif line and not points:
                points.append(line)
        return points[:num_points]

    def extract_keywords(
        self,
        content: str,
        num_keywords: int = 10
    ) -> list:
        """
        提取关键词

        Args:
            content: 内容
            num_keywords: 关键词数量

        Returns:
            关键词列表
        """
        if not self.client:
            return []

        try:
            prompt = f"""请从以下内容中提取 {num_keywords} 个最重要的关键词，用逗号分隔。

内容：
{content}

请直接输出关键词，不要包含其他说明。"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个关键词提取助手。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=200
            )

            keywords_text = response.choices[0].message.content.strip()
            keywords = [k.strip() for k in keywords_text.split(',') if k.strip()]
            return keywords[:num_keywords]

        except Exception as e:
            logger.error(f"关键词提取失败: {e}")
            return []

    def is_available(self) -> bool:
        """
        检查 AI 服务是否可用

        Returns:
            是否可用
        """
        return self.client is not None and bool(self.api_key)

    def test_connection(self) -> bool:
        """
        测试连接

        Returns:
            是否连接成功
        """
        if not self.client:
            return False

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": "Hello"}
                ],
                max_tokens=10
            )
            return response is not None
        except Exception as e:
            logger.error(f"连接测试失败: {e}")
            return False
