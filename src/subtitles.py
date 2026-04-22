# -*- coding: utf-8 -*-
"""
字幕生成模块 - 根据脚本生成SRT格式字幕
支持抖音风格字幕样式：白色文字、黑色描边、底部居中
"""

import logging
import re
from pathlib import Path
from typing import List, Tuple


class SubtitleGenerator:
    """字幕生成器"""

    def __init__(self):
        """初始化字幕生成器"""
        self.logger = logging.getLogger(__name__)

    def generate(self, script: str, output_path: str) -> str:
        """
        根据脚本生成SRT字幕文件

        Args:
            script: 视频脚本内容
            output_path: 输出SRT文件路径

        Returns:
            生成的字幕文件路径
        """
        self.logger.debug(f"正在生成字幕文件: {output_path}")

        # 解析脚本为字幕条目
        if not script or not script.strip():
            self.logger.warning("脚本为空，未生成字幕")
            # 写入空SRT文件
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w", encoding="utf-8") as f:
                f.write("")
            return output_path

        entries = self._parse_script(script)

        # 生成SRT格式内容
        srt_content = self._generate_srt(entries)

        # 写入文件
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(srt_content)

        self.logger.info(f"字幕文件已生成: {output_path}")
        return output_path

    def _parse_script(self, script: str) -> List[Tuple[str, float, float]]:
        """
        解析脚本为字幕条目

        Args:
            script: 脚本内容（每行一段）

        Returns:
            列表，每个元素为(文本, 开始时间, 结束时间)
        """
        if not script:
            return []

        lines = [line.strip() for line in script.strip().split('\n') if line.strip()]

        if not lines:
            return []

        entries = []
        # 假设每段话平均2秒
        duration_per_line = 2.0

        for i, line in enumerate(lines):
            start_time = i * duration_per_line
            end_time = start_time + duration_per_line
            entries.append((line, start_time, end_time))

        self.logger.debug(f"解析出 {len(entries)} 个字幕条目")
        return entries

    def _generate_srt(self, entries: List[Tuple[str, float, float]]) -> str:
        """
        生成SRT格式字幕内容

        Args:
            entries: 字幕条目列表

        Returns:
            SRT格式字符串
        """
        srt_parts = []

        for i, (text, start, end) in enumerate(entries, 1):
            # 格式化时间码
            start_timecode = self._format_timecode(start)
            end_timecode = self._format_timecode(end)

            # SRT格式：序号\n开始时间 --> 结束时间\n文本\n\n
            srt_parts.append(f"{i}\n{start_timecode} --> {end_timecode}\n{text}")

        return "\n\n".join(srt_parts)

    def _format_timecode(self, seconds: float) -> str:
        """
        将秒数转换为SRT时间码格式

        Args:
            seconds: 秒数

        Returns:
            HH:MM:SS,mmm 格式的时间码
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)

        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def get_douyin_style_params(self) -> dict:
        """
        获取抖音风格字幕样式参数

        Returns:
            样式参数字典
        """
        return {
            "font": "SimHei",  # 黑体
            "font_size": 60,
            "color": "white",
            "stroke_color": "black",
            "stroke_width": 3,
            "position": "bottom",
            "margin": 0.15  # 距底部15%
        }