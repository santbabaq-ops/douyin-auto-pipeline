# -*- coding: utf-8 -*-
"""
抖音自动视频生成管道 - 核心模块
包含：话题发现、脚本生成、TTS配音、字幕生成、视频合成、图片生成
"""

__version__ = "1.0.0"
__author__ = "douyin-auto-pipeline"

from .topics import TopicDiscovery
from .script import ScriptGenerator
from .tts import TTSGenerator
from .subtitles import SubtitleGenerator
from .video import VideoComposer
from .images import ImageGenerator

__all__ = [
    "TopicDiscovery",
    "ScriptGenerator",
    "TTSGenerator",
    "SubtitleGenerator",
    "VideoComposer",
    "ImageGenerator",
]