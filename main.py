#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抖音自动视频生成管道 - CLI入口点
功能：批量生成抖音视频，支持自动选题、脚本生成、TTS配音、字幕和视频合成
"""

import os
import sys
import logging
from pathlib import Path
from typing import Optional

import click
import yaml

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.topics import TopicDiscovery
from src.script import ScriptGenerator
from src.tts import TTSGenerator
from src.subtitles import SubtitleGenerator
from src.video import VideoComposer
from src.images import ImageGenerator


def load_config(config_path: str = "config.yaml") -> dict:
    """加载配置文件"""
    config_file = Path(__file__).parent / config_path
    if not config_file.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_file}")

    with open(config_file, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_logging(verbose: bool = False):
    """设置日志配置"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """抖音自动视频生成管道 - 批量生成短视频"""
    pass


@cli.command()
@click.option("--count", "-c", default=1, help="生成视频数量")
@click.option("--topic", "-t", default=None, help="指定话题（不指定则随机选择）")
@click.option("--config", default="config.yaml", help="配置文件路径")
@click.option("--verbose", "-v", is_flag=True, help="详细输出")
def generate(count: int, topic: Optional[str], config: str, verbose: bool):
    """生成视频

    示例:
        python main.py generate --count 5
        python main.py generate --count 3 --topic 科技
        python main.py generate -c 1 -t 美食 -v
    """
    setup_logging(verbose)
    logger = logging.getLogger(__name__)

    try:
        # 加载配置
        cfg = load_config(config)
        logger.info(f"已加载配置: {config}")

        # 确保输出目录存在
        output_dir = Path(__file__).parent / "output"
        output_dir.mkdir(exist_ok=True)

        # 初始化各模块
        topic_discovery = TopicDiscovery(cfg.get("topics", {}))
        script_gen = ScriptGenerator(cfg.get("llm", {}))
        tts_gen = TTSGenerator(cfg.get("tts", {}))
        subtitle_gen = SubtitleGenerator()
        image_gen = ImageGenerator()
        video_composer = VideoComposer(cfg.get("video", {}))

        # 生成进度条
        with click.progressbar(
            length=count,
            label="生成视频",
            show_eta=True,
            item_show_func=lambda x: f"第 {x or 0}/{count} 个" if x else ""
        ) as bar:
            for i in range(count):
                bar.update(0)
                current = i + 1
                bar.item_show_func = lambda x, c=current: f"第 {c}/{count} 个"

                try:
                    logger.info(f"=== 开始生成第 {current}/{count} 个视频 ===")

                    # 1. 获取话题
                    if topic:
                        selected_topic = topic
                        logger.info(f"使用指定话题: {selected_topic}")
                    else:
                        selected_topic = topic_discovery.get_random_topic()
                        logger.info(f"随机选择话题: {selected_topic}")

                    # 2. 生成脚本
                    logger.info("正在生成脚本...")
                    script_result = script_gen.generate(selected_topic)
                    script_text = script_result["script"]
                    duration = script_result.get("duration", 30)
                    logger.info(f"脚本生成完成，时长: {duration}秒")

                    # 3. 生成TTS音频
                    logger.info("正在生成TTS音频...")
                    audio_path = output_dir / f"audio_{current}.mp3"
                    tts_gen.generate(script_text, str(audio_path))
                    logger.info(f"TTS音频已保存: {audio_path}")

                    # 4. 生成字幕
                    logger.info("正在生成字幕...")
                    subtitle_path = output_dir / f"subtitle_{current}.srt"
                    subtitle_gen.generate(script_text, str(subtitle_path))
                    logger.info(f"字幕已保存: {subtitle_path}")

                    # 5. 生成背景图片
                    logger.info("正在生成背景图片...")
                    bg_image_path = output_dir / f"bg_{current}.png"
                    image_gen.generate_background(str(bg_image_path))
                    logger.info(f"背景图片已保存: {bg_image_path}")

                    # 6. 合成视频
                    logger.info("正在合成视频...")
                    video_path = output_dir / f"video_{current}.mp4"
                    video_composer.compose(
                        background_image=str(bg_image_path),
                        subtitle_file=str(subtitle_path),
                        audio_file=str(audio_path),
                        output_file=str(video_path),
                        duration=duration
                    )
                    logger.info(f"视频已保存: {video_path}")

                    # 清理临时文件
                    for temp_file in [audio_path, subtitle_path, bg_image_path]:
                        if temp_file.exists():
                            temp_file.unlink()

                    logger.info(f"=== 第 {current}/{count} 个视频生成完成 ===")

                except Exception as e:
                    logger.error(f"生成第 {current}/{count} 个视频时出错: {e}")
                    if verbose:
                        import traceback
                        traceback.print_exc()
                    continue

                bar.update(1)

        click.echo(f"\n完成！视频已保存到: {output_dir}")

    except FileNotFoundError as e:
        click.echo(f"错误: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        logger.error(f"程序执行出错: {e}")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@cli.command()
@click.option("--config", default="config.yaml", help="配置文件路径")
def list_topics(config: str):
    """获取当前热门话题列表"""
    setup_logging(False)
    logger = logging.getLogger(__name__)

    try:
        cfg = load_config(config)
        topic_discovery = TopicDiscovery(cfg.get("topics", {}))

        click.echo("正在获取热门话题...")
        topics = topic_discovery.get_trending_topics()

        if not topics:
            click.echo("未获取到话题")
            return

        click.echo(f"\n获取到 {len(topics)} 个热门话题:\n")
        for i, t in enumerate(topics, 1):
            click.echo(f"{i}. {t}")

    except Exception as e:
        click.echo(f"错误: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--topic", "-t", required=True, help="话题名称")
@click.option("--config", default="config.yaml", help="配置文件路径")
def preview_script(topic: str, config: str):
    """预览指定话题的脚本生成结果"""
    setup_logging(True)
    logger = logging.getLogger(__name__)

    try:
        cfg = load_config(config)
        script_gen = ScriptGenerator(cfg.get("llm", {}))

        click.echo(f"正在为话题「{topic}」生成脚本...\n")
        result = script_gen.generate(topic)

        click.echo("=" * 50)
        click.echo("生成的脚本:")
        click.echo("=" * 50)
        click.echo(result["script"])
        click.echo("=" * 50)
        click.echo(f"\n预估时长: {result.get('duration', 30)} 秒")

    except Exception as e:
        click.echo(f"错误: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()