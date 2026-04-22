# -*- coding: utf-8 -*-
"""
脚本生成模块 - 使用LLM API生成视频脚本
支持OpenAI兼容接口，可配置自定义API端点
"""

import json
import logging
import re
from typing import Dict

from openai import OpenAI


class ScriptGenerator:
    """视频脚本生成器"""

    SYSTEM_PROMPT = """你是一位专业的抖音短视频编剧，擅长创作吸引人的短视频脚本。

要求：
1. 脚本时长15-60秒，适合抖音平台
2. 语言生动、口语化，符合抖音风格
3. 开场要吸引眼球（前3秒要有亮点）
4. 内容积极正面，避免敏感话题
5. 每段话控制在10字以内，便于配音和字幕
6. 脚本格式：分段输出，每段一行

输出格式：
直接输出脚本内容，每段话用换行分隔，不要加序号或其他标记。"""

    USER_TEMPLATE = """请为以下话题创作一个抖音短视频脚本：

话题：{topic}

要求：
- 时长15-60秒
- 适合抖音平台播出
- 语言生动有趣
- 便于配音和添加字幕

请直接输出脚本内容："""

    def __init__(self, config: dict):
        """
        初始化脚本生成器

        Args:
            config: LLM配置字典，包含base_url、api_key、model等
        """
        self.config = config
        self.base_url = config.get("base_url", "https://api.openai.com/v1")
        self.model = config.get("model", "gpt-3.5-turbo")
        self.timeout = config.get("timeout", 120)
        self.min_duration = config.get("min_duration", 15)
        self.max_duration = config.get("max_duration", 60)

        # 初始化OpenAI客户端
        self.client = OpenAI(
            base_url=self.base_url,
            api_key=config.get("api_key", ""),
            timeout=self.timeout
        )

        self.logger = logging.getLogger(__name__)

    def generate(self, topic: str) -> Dict:
        """
        为指定话题生成视频脚本

        Args:
            topic: 视频话题

        Returns:
            包含script（脚本内容）和duration（预估时长）的字典
        """
        self.logger.info(f"正在为话题「{topic}」生成脚本...")

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": self.USER_TEMPLATE.format(topic=topic)}
                ],
                temperature=0.8,
                max_tokens=500
            )

            script = response.choices[0].message.content.strip()
            duration = self._estimate_duration(script)

            self.logger.debug(f"生成脚本内容: {script[:100]}...")
            self.logger.info(f"脚本预估时长: {duration}秒")

            return {
                "script": script,
                "duration": duration,
                "topic": topic
            }

        except Exception as e:
            self.logger.error(f"生成脚本失败: {e}")
            raise

    def _estimate_duration(self, script: str) -> int:
        """
        估算脚本朗读时长

        Args:
            script: 脚本内容

        Returns:
            预估时长（秒）
        """
        # 计算中文字符数
        chinese_chars = len(re.findall(r'[一-鿿]', script))
        # 计算其他字符（英文、数字等）
        other_chars = len(script) - chinese_chars

        # 中文约3字/秒，英文约5字符/秒
        char_duration = chinese_chars / 3.0 + other_chars / 5.0

        # 加上句子间的停顿（每行约0.3秒）
        lines = script.strip().split('\n')
        pause_duration = len(lines) * 0.3

        total_duration = char_duration + pause_duration

        # 限制在指定范围内
        return int(max(self.min_duration, min(self.max_duration, total_duration)))