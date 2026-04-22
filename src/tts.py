# -*- coding: utf-8 -*-
"""
TTS配音模块 - 使用Microsoft Edge TTS生成中文语音
支持edge-tts的所有中文语音，如zh-CN-XiaoxiaoNeural
"""

import asyncio
import logging
import os
from pathlib import Path
from typing import Optional

import edge_tts


class TTSGenerator:
    """文本转语音生成器"""

    def __init__(self, config: dict):
        """
        初始化TTS生成器

        Args:
            config: TTS配置字典，包含voice、rate、pitch等
        """
        self.config = config
        self.voice = config.get("voice", "zh-CN-XiaoxiaoNeural")
        # 规范化rate和pitch格式，确保零值有'+'前缀（edge-tts要求）
        self.rate = self._normalize_rate_pitch(config.get("rate", "0%"))
        self.pitch = self._normalize_rate_pitch(config.get("pitch", "0Hz"))

        self.logger = logging.getLogger(__name__)

    def _normalize_rate_pitch(self, value: str) -> str:
        """
        规范化rate或pitch值，确保符合edge-tts格式要求

        edge-tts要求：
        - rate: "+0%" 表示零速度，"+10%" 表示快10%，"-10%" 表示慢10%
        - pitch: "+0Hz" 表示零音调

        如果传入 "0%" 或 "0Hz"（无符号），自动添加'+'前缀

        Args:
            value: rate或pitch值

        Returns:
            规范化后的值
        """
        if not value:
            return "+0%"

        value = str(value).strip()

        # 如果已经是带符号的格式，直接返回
        if value.startswith(('+', '-')):
            return value

        # 处理无符号的零值（如 "0%", "0Hz"）
        if value.replace('%', '').replace('Hz', '').isdigit():
            # 转换为带符号格式
            if value.endswith('Hz'):
                return '+' + value
            elif value.endswith('%'):
                return '+' + value
            else:
                return '+' + value + '%'

        # 其他情况返回原值
        return value

    async def _generate_async(self, text: str, output_path: str) -> str:
        """
        异步生成TTS音频

        Args:
            text: 要转换的文本
            output_path: 输出文件路径

        Returns:
            生成的音频文件路径
        """
        self.logger.debug(
            f"正在生成TTS音频: voice={self.voice}, rate={self.rate}, pitch={self.pitch}"
        )

        # 确保输出目录存在
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # 创建communicate对象
        communicate = edge_tts.Communicate(
            text,
            voice=self.voice,
            rate=self.rate,
            pitch=self.pitch
        )

        # 生成音频文件
        await communicate.save(output_path)

        self.logger.info(f"TTS音频已生成: {output_path}")
        return output_path

    def generate(self, text: str, output_path: str) -> str:
        """
        生成TTS音频文件

        Args:
            text: 要转换的文本
            output_path: 输出文件路径

        Returns:
            生成的音频文件路径
        """
        try:
            # 在Windows上使用asyncio
            if os.name == 'nt':
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    return loop.run_until_complete(self._generate_async(text, output_path))
                finally:
                    loop.close()
            else:
                # 在Unix系统上使用asyncio.run
                return asyncio.run(self._generate_async(text, output_path))

        except Exception as e:
            self.logger.error(f"TTS生成失败: {e}")
            raise

    def get_available_voices(self) -> list:
        """
        获取可用的中文语音列表

        Returns:
            可用语音列表
        """
        try:
            voices = asyncio.run(edge_tts.list_voices())
            chinese_voices = [
                v for v in voices
                if v["Locale"].startswith("zh-")
            ]
            return chinese_voices
        except Exception as e:
            self.logger.error(f"获取语音列表失败: {e}")
            return []

    def preview_voice(self, text: str = "你好，这是语音测试。") -> Optional[str]:
        """
        预览语音（生成到临时文件）

        Args:
            text: 预览文本

        Returns:
            临时音频文件路径
        """
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            temp_path = f.name

        try:
            self.generate(text, temp_path)
            return temp_path
        except Exception as e:
            self.logger.error(f"语音预览失败: {e}")
            return None