"""
离线摘要模块
使用离线算法生成内容摘要
"""

import logging
from typing import List, Optional
import re

logger = logging.getLogger(__name__)


class OfflineSummarizer:
    """离线摘要生成器类"""

    def __init__(self, algorithm: str = 'textrank'):
        """
        初始化离线摘要生成器

        Args:
            algorithm: 算法类型（textrank/tfidf/bert）
        """
        self.algorithm = algorithm
        self._initialize_model()

    def _initialize_model(self):
        """初始化摘要模型"""
        if self.algorithm == 'bert':
            try:
                from transformers import pipeline
                logger.info("使用 BERT 模型进行摘要")
                self.summarizer = pipeline(
                    "summarization",
                    model="facebook/bart-large-cnn",
                    tokenizer="facebook/bart-large-cnn"
                )
            except ImportError:
                logger.warning("未安装 transformers，回退到 TextRank")
                self.algorithm = 'textrank'
                self.summarizer = None
        else:
            self.summarizer = None

    def summarize(
        self,
        content: str,
        max_length: int = 200,
        num_points: int = 3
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

        if self.algorithm == 'bert' and self.summarizer:
            return self._bert_summarize(content, max_length)
        elif self.algorithm == 'tfidf':
            return self._tfidf_summarize(content, num_points)
        else:
            return self._textrank_summarize(content, num_points)

    def _bert_summarize(self, content: str, max_length: int) -> str:
        """
        使用 BERT 模型生成摘要

        Args:
            content: 原始内容
            max_length: 最大长度

        Returns:
            摘要文本
        """
        try:
            # 限制输入长度
            if len(content) > 1024:
                content = content[:1024]

            result = self.summarizer(
                content,
                max_length=max_length,
                min_length=30,
                do_sample=False
            )
            return result[0]['summary_text']
        except Exception as e:
            logger.error(f"BERT 摘要生成失败: {e}")
            return self._textrank_summarize(content, 3)

    def _textrank_summarize(self, content: str, num_points: int) -> str:
        """
        使用 TextRank 算法生成摘要

        Args:
            content: 原始内容
            num_points: 关键点数量

        Returns:
            摘要文本
        """
        sentences = self._split_sentences(content)
        if len(sentences) <= num_points:
            return '\n'.join([f"- {s}" for s in sentences])

        # 计算句子相似度矩阵
        similarity_matrix = self._build_similarity_matrix(sentences)

        # 应用 PageRank 算法
        scores = self._pagerank(similarity_matrix)

        # 选择得分最高的句子
        ranked_sentences = sorted(
            [(score, idx, sentence) for idx, (score, sentence) in enumerate(zip(scores, sentences))],
            reverse=True
        )

        top_sentences = sorted(
            [sentence for _, idx, sentence in ranked_sentences[:num_points]],
            key=lambda s: sentences.index(s)
        )

        return '\n'.join([f"- {s}" for s in top_sentences])

    def _tfidf_summarize(self, content: str, num_points: int) -> str:
        """
        使用 TF-IDF 算法生成摘要

        Args:
            content: 原始内容
            num_points: 关键点数量

        Returns:
            摘要文本
        """
        sentences = self._split_sentences(content)
        if len(sentences) <= num_points:
            return '\n'.join([f"- {s}" for s in sentences])

        # 计算词频
        word_freq = self._calculate_word_frequency(content)

        # 计算句子得分
        sentence_scores = []
        for sentence in sentences:
            score = sum(word_freq.get(word, 0) for word in sentence.split())
            sentence_scores.append((score, sentence))

        # 选择得分最高的句子
        sentence_scores.sort(reverse=True)
        top_sentences = [sentence for _, sentence in sentence_scores[:num_points]]

        return '\n'.join([f"- {s}" for s in top_sentences])

    def _split_sentences(self, content: str) -> List[str]:
        """
        分割句子

        Args:
            content: 内容

        Returns:
            句子列表
        """
        # 移除代码块
        content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)

        # 分割句子
        sentences = re.split(r'[。！？.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip() and len(s) > 10]

        return sentences

    def _build_similarity_matrix(self, sentences: List[str]) -> List[List[float]]:
        """
        构建句子相似度矩阵

        Args:
            sentences: 句子列表

        Returns:
            相似度矩阵
        """
        n = len(sentences)
        matrix = [[0.0] * n for _ in range(n)]

        for i in range(n):
            for j in range(n):
                if i != j:
                    matrix[i][j] = self._sentence_similarity(sentences[i], sentences[j])

        return matrix

    def _sentence_similarity(self, sentence1: str, sentence2: str) -> float:
        """
        计算两个句子的相似度（基于 Jaccard 相似度）

        Args:
            sentence1: 句子1
            sentence2: 句子2

        Returns:
            相似度值
        """
        words1 = set(sentence1.split())
        words2 = set(sentence2.split())

        intersection = len(words1 & words2)
        union = len(words1 | words2)

        return intersection / union if union > 0 else 0.0

    def _pagerank(
        self,
        matrix: List[List[float]],
        damping_factor: float = 0.85,
        max_iterations: int = 100,
        tolerance: float = 1e-6
    ) -> List[float]:
        """
        PageRank 算法

        Args:
            matrix: 相似度矩阵
            damping_factor: 阻尼因子
            max_iterations: 最大迭代次数
            tolerance: 收敛阈值

        Returns:
            PageRank 得分
        """
        n = len(matrix)
        scores = [1.0 / n] * n

        for _ in range(max_iterations):
            new_scores = []
            for i in range(n):
                score = (1 - damping_factor) / n
                for j in range(n):
                    if matrix[j][i] > 0:
                        row_sum = sum(matrix[j])
                        if row_sum > 0:
                            score += damping_factor * matrix[j][i] / row_sum * scores[j]
                new_scores.append(score)

            # 检查收敛
            diff = sum(abs(new_scores[i] - scores[i]) for i in range(n))
            if diff < tolerance:
                break

            scores = new_scores

        return scores

    def _calculate_word_frequency(self, content: str) -> dict:
        """
        计算词频

        Args:
            content: 内容

        Returns:
            词频字典
        """
        words = re.findall(r'\w+', content.lower())
        word_freq = {}

        for word in words:
            if len(word) > 2:  # 过滤短词
                word_freq[word] = word_freq.get(word, 0) + 1

        return word_freq

    def extract_key_points(
        self,
        content: str,
        num_points: int = 5
    ) -> List[str]:
        """
        提取关键点

        Args:
            content: 内容
            num_points: 关键点数量

        Returns:
            关键点列表
        """
        summary = self.summarize(content, num_points=num_points)
        return [line.lstrip('- ').strip() for line in summary.split('\n') if line.strip()]

    def extract_keywords(self, content: str, num_keywords: int = 10) -> List[str]:
        """
        提取关键词

        Args:
            content: 内容
            num_keywords: 关键词数量

        Returns:
            关键词列表
        """
        word_freq = self._calculate_word_frequency(content)
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, _ in sorted_words[:num_keywords]]
