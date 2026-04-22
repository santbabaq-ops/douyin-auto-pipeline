# -*- coding: utf-8 -*-
"""
视频合成模块 - 使用MoviePy将背景图、字幕、音频合成为最终视频
输出格式：1080x1920 (9:16竖屏)，30fps，H264编码
"""

import logging
from pathlib import Path
from typing import Optional

from moviepy import (
    ImageClip,
    AudioClip,
    AudioFileClip,
    VideoFileClip,
    CompositeVideoClip,
    ColorClip,
    TextClip
)
from moviepy.video.fx import Loop, FadeIn, FadeOut
from PIL import Image


class VideoComposer:
    """视频合成器"""

    def __init__(self, config: dict):
        """
        初始化视频合成器

        Args:
            config: 视频配置字典
        """
        self.config = config
        self.width = config.get("width", 1080)
        self.height = config.get("height", 1920)
        self.fps = config.get("fps", 30)
        self.bitrate = config.get("bitrate", "8M")

        # 字幕样式配置
        subtitle_config = config.get("subtitle", {})
        self.subtitle_color = subtitle_config.get("color", "white")
        self.subtitle_font_size = subtitle_config.get("font_size", 60)
        self.subtitle_position = subtitle_config.get("position", 0.15)  # 距底部15%
        self.subtitle_stroke_color = subtitle_config.get("stroke_color", "black")
        self.subtitle_stroke_width = subtitle_config.get("stroke_width", 3)

        self.logger = logging.getLogger(__name__)

    def compose(
        self,
        background_image: str,
        subtitle_file: str,
        audio_file: str,
        output_file: str,
        duration: float,
        background_color: tuple = (30, 30, 30)
    ) -> str:
        """
        合成最终视频

        Args:
            background_image: 背景图片路径
            subtitle_file: SRT字幕文件路径
            audio_file: 音频文件路径
            output_file: 输出视频文件路径
            duration: 视频时长（秒）
            background_color: 备用背景颜色（当背景图片无效时）

        Returns:
            生成的视频文件路径
        """
        self.logger.info(f"开始合成视频: {output_file}")
        self.logger.debug(
            f"参数: duration={duration}s, {self.width}x{self.height}@{self.fps}fps"
        )

        # 确保bitrate是字符串格式（如'8000k'）
        bitrate_str = str(self.bitrate)
        if bitrate_str.isdigit():
            bitrate_str = bitrate_str + 'k'

        try:
            # 确保输出目录存在
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # 加载背景图片
            bg_clip = self._load_background(background_image, duration, background_color)

            # 加载音频
            audio_clip = self._load_audio(audio_file, duration)

            # 创建字幕
            subtitle_clips = self._create_subtitle_clips(subtitle_file, duration)

            # 合成视频
            if subtitle_clips:
                final_clip = CompositeVideoClip(
                    [bg_clip] + subtitle_clips,
                    size=(self.width, self.height)
                )
            else:
                final_clip = bg_clip

            # 添加音频
            final_clip = final_clip.with_audio(audio_clip)

            # 设置时长
            final_clip = final_clip.with_duration(duration)

            # 导出视频
            self.logger.info("正在导出视频（这可能需要几分钟）...")
            final_clip.write_videofile(
                output_file,
                fps=self.fps,
                codec="libx264",
                audio_codec="aac",
                bitrate=bitrate_str,
                preset="medium",
                logger=None  # 禁用moviepy的日志输出
            )

            # 清理资源
            final_clip.close()
            bg_clip.close()
            audio_clip.close()

            self.logger.info(f"视频合成完成: {output_file}")
            return output_file

        except Exception as e:
            self.logger.error(f"视频合成失败: {e}")
            raise

    def _load_background(
        self,
        image_path: str,
        duration: float,
        fallback_color: tuple
    ) -> ImageClip:
        """
        加载背景图片

        Args:
            image_path: 图片路径
            duration: 时长
            fallback_color: 备用颜色

        Returns:
            背景ImageClip
        """
        image_file = Path(image_path)

        if image_file.exists() and image_file.stat().st_size > 0:
            try:
                self.logger.debug(f"加载背景图片: {image_path}")

                # 使用PIL进行裁剪（moviepy 2.x 移除了crop方法）
                with Image.open(image_path) as img:
                    # 计算缩放比例，确保填满目标尺寸
                    scale_w = self.width / img.width
                    scale_h = self.height / img.height
                    scale = max(scale_w, scale_h)

                    # 计算新的尺寸
                    new_w = int(img.width * scale)
                    new_h = int(img.height * scale)

                    # 缩放图片
                    img = img.resize((new_w, new_h), Image.LANCZOS)

                    # 计算居中裁剪的坐标
                    left = (new_w - self.width) // 2
                    top = (new_h - self.height) // 2
                    right = left + self.width
                    bottom = top + self.height

                    # 裁剪到目标尺寸
                    img = img.crop((left, top, right, bottom))

                    # 临时保存裁剪后的图片
                    temp_path = image_file.parent / f"_temp_bg_{image_file.stem}.png"
                    img.save(temp_path, "PNG")

                clip = ImageClip(str(temp_path)).with_duration(duration)

                # 清理临时文件
                try:
                    temp_path.unlink()
                except Exception:
                    pass

                return clip

            except Exception as e:
                self.logger.warning(f"加载背景图片失败，使用纯色背景: {e}")

        # 使用纯色背景
        self.logger.debug(f"使用纯色背景: {fallback_color}")
        return ColorClip(size=(self.width, self.height), color=fallback_color).with_duration(duration)

    def _load_audio(self, audio_path: str, duration: float) -> AudioClip:
        """
        加载音频文件

        Args:
            audio_path: 音频文件路径
            duration: 目标时长

        Returns:
            音频AudioClip
        """
        audio_file = Path(audio_path)

        if not audio_file.exists():
            self.logger.warning(f"音频文件不存在: {audio_path}，生成静音")
            return AudioClip(make_frame=lambda t: 0, duration=duration)

        try:
            self.logger.debug(f"加载音频: {audio_path}")
            audio = AudioFileClip(audio_path)

            # 如果音频比目标时长短，循环播放
            if audio.duration < duration:
                audio = audio.with_duration(duration)
            else:
                # 截断到目标时长
                audio = audio.subclipped(0, duration)

            return audio

        except Exception as e:
            self.logger.warning(f"加载音频失败: {e}，生成静音")
            return AudioClip(make_frame=lambda t: 0, duration=duration)

    def _create_subtitle_clips(self, subtitle_file: str, duration: float):
        """
        从SRT文件创建字幕Clip列表

        Args:
            subtitle_file: SRT字幕文件路径
            duration: 视频时长

        Returns:
            字幕Clip列表
        """
        subtitle_path = Path(subtitle_file)

        if not subtitle_path.exists():
            self.logger.warning(f"字幕文件不存在: {subtitle_file}")
            return []

        try:
            # 读取SRT文件
            with open(subtitle_path, "r", encoding="utf-8") as f:
                content = f.read()

            clips = []
            entries = self._parse_srt(content)

            for text, start, end in entries:
                # 创建TextClip
                txt_clip = TextClip(
                    text,
                    font="SimHei.ttf",  # 需要系统中安装黑体
                    font_size=self.subtitle_font_size,
                    color=self.subtitle_color,
                    stroke_color=self.subtitle_stroke_color,
                    stroke_width=self.subtitle_stroke_width,
                    size=(self.width, None),
                    method="center",
                    align="center"
                )

                # 设置位置（底部居中）
                txt_clip = txt_clip.with_position(
                    ("center", f"center {int(self.height * (1 - self.subtitle_position))}")
                )

                # 设置时长
                txt_clip = txt_clip.with_duration(end - start).with_start(start)

                clips.append(txt_clip)

            self.logger.debug(f"创建了 {len(clips)} 个字幕Clip")
            return clips

        except Exception as e:
            self.logger.warning(f"创建字幕失败: {e}")
            return []

    def _parse_srt(self, content: str) -> list:
        """
        解析SRT字幕内容

        Args:
            content: SRT文件内容

        Returns:
            列表，每个元素为(文本, 开始时间, 结束时间)
        """
        entries = []
        blocks = content.strip().split("\n\n")

        for block in blocks:
            lines = block.strip().split("\n")
            if len(lines) < 3:
                continue

            # 第二行是时间码
            time_line = lines[1]
            if "-->" not in time_line:
                continue

            start_str, end_str = time_line.split("-->")
            start = self._parse_timecode(start_str.strip())
            end = self._parse_timecode(end_str.strip())

            # 第三行开始是文本
            text = "\n".join(lines[2:])

            entries.append((text, start, end))

        return entries

    def _parse_timecode(self, timecode: str) -> float:
        """
        解析SRT时间码为秒数

        Args:
            timecode: SRT格式时间码 (HH:MM:SS,mmm)

        Returns:
            秒数
        """
        # 移除逗号
        timecode = timecode.replace(",", ":")
        parts = timecode.split(":")

        if len(parts) == 4:
            h, m, s, ms = parts
            return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
        elif len(parts) == 3:
            h, m, s = parts
            return int(h) * 3600 + int(m) * 60 + float(s)

        return 0.0