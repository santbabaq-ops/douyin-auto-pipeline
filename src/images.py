# -*- coding: utf-8 -*-
"""
图片生成模块 - 生成视频背景图片
当前版本：纯色/渐变背景生成器
后续可扩展：集成DALL-E、Stable Diffusion等AI图片生成服务
"""

import logging
import random
from pathlib import Path
from typing import Tuple, Optional

from PIL import Image, ImageDraw, ImageFilter


class ImageGenerator:
    """图片生成器"""

    # 预设的抖音风格配色方案
    COLOR_PALETTES = [
        # 渐变配色方案
        [(46, 204, 113), (26, 188, 156)],   # 翡翠绿渐变
        [(52, 152, 219), (41, 128, 185)],    # 天蓝渐变
        [(155, 89, 182), (142, 68, 173)],    # 紫罗兰渐变
        [(230, 126, 34), (211, 84, 0)],      # 橙色渐变
        [(231, 76, 60), (192, 57, 43)],      # 红色渐变
        [(241, 196, 15), (243, 156, 18)],    # 金黄渐变
        [(26, 188, 156), (22, 160, 133)],    # 青绿渐变
        [(155, 89, 182), (108, 63, 160)],    # 深紫渐变
        # 纯色配色方案
        [(46, 204, 113)],   # 翡翠绿
        [(52, 152, 219)],   # 天蓝
        [(155, 89, 182)],   # 紫罗兰
        [(230, 126, 34)],   # 橙色
        [(22, 160, 133)],   # 青绿
        [(108, 63, 160)],   # 深紫
        [(239, 72, 95)],    # 玫红
        [(255, 159, 26)],    # 明黄
    ]

    def __init__(self):
        """初始化图片生成器"""
        self.logger = logging.getLogger(__name__)

    def generate_background(
        self,
        output_path: str,
        width: int = 1080,
        height: int = 1920,
        style: str = "gradient"
    ) -> str:
        """
        生成背景图片

        Args:
            output_path: 输出文件路径
            width: 图片宽度
            height: 图片高度
            style: 背景样式 ("gradient", "solid", "noise")

        Returns:
            生成的图片路径
        """
        self.logger.debug(f"生成背景图片: {output_path} ({width}x{height}, style={style})")

        # 确保输出目录存在
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        if style == "gradient":
            img = self._create_gradient_background(width, height)
        elif style == "solid":
            img = self._create_solid_background(width, height)
        elif style == "noise":
            img = self._create_noisy_background(width, height)
        else:
            self.logger.warning(f"未知背景样式: {style}，使用渐变背景")
            img = self._create_gradient_background(width, height)

        # 保存图片
        img.save(output_path, "PNG")
        self.logger.info(f"背景图片已保存: {output_path}")

        return output_path

    def _create_gradient_background(self, width: int, height: int) -> Image.Image:
        """
        创建渐变背景

        Args:
            width: 宽度
            height: 高度

        Returns:
            PIL Image对象
        """
        # 随机选择一个渐变配色
        palette = random.choice(self.COLOR_PALETTES)
        color1 = palette[0]
        color2 = palette[1] if len(palette) > 1 else palette[0]

        # 创建图片
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)

        # 绘制垂直渐变
        for y in range(height):
            # 计算渐变比例
            ratio = y / height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)

            draw.line([(0, y), (width, y)], fill=(r, g, b))

        return img

    def _create_solid_background(self, width: int, height: int) -> Image.Image:
        """
        创建纯色背景

        Args:
            width: 宽度
            height: 高度

        Returns:
            PIL Image对象
        """
        # 随机选择一个纯色配色
        palette = random.choice(self.COLOR_PALETTES)
        color = palette[0]

        img = Image.new("RGB", (width, height), color)

        # 添加微弱的渐变效果使其不那么单调
        draw = ImageDraw.Draw(img)
        for i in range(20):
            alpha = int(30 * (1 - i / 20))
            overlay_color = (
                max(0, color[0] - alpha),
                max(0, color[1] - alpha),
                max(0, color[2] - alpha)
            )
            y = int(height * i / 20)
            draw.rectangle([(0, y), (width, y + height // 40)], fill=overlay_color)

        return img

    def _create_noisy_background(self, width: int, height: int) -> Image.Image:
        """
        创建噪点风格背景

        Args:
            width: 宽度
            height: 高度

        Returns:
            PIL Image对象
        """
        # 先创建渐变底色
        img = self._create_gradient_background(width, height)

        # 添加噪点
        pixels = img.load()
        for _ in range(width * height // 20):  # 5%的像素添加噪点
            x = random.randint(0, width - 1)
            y = random.randint(0, height - 1)
            r, g, b = pixels[x, y]
            noise = random.randint(-30, 30)
            pixels[x, y] = (
                max(0, min(255, r + noise)),
                max(0, min(255, g + noise)),
                max(0, min(255, b + noise))
            )

        # 轻微模糊
        img = img.filter(ImageFilter.GaussianBlur(radius=1))

        return img

    def generate_with_ai(
        self,
        prompt: str,
        output_path: str,
        api_key: Optional[str] = None
    ) -> str:
        """
        使用AI生成图片（预留接口）

        Args:
            prompt: 图片描述提示词
            output_path: 输出文件路径
            api_key: AI API密钥

        Returns:
            生成的图片路径

        Note:
            此方法为预留接口，后续可集成DALL-E、Stable Diffusion等服务
        """
        self.logger.warning(
            "AI图片生成功能尚未实现，请使用本地背景图片或等待后续更新"
        )
        raise NotImplementedError(
            "AI图片生成功能预留接口，当前版本请使用generate_background方法"
        )


# 预留：未来可集成的AI图片生成服务
class DalleImageGenerator(ImageGenerator):
    """DALL-E图片生成器（预留）"""

    def __init__(self, api_key: str):
        super().__init__()
        self.api_key = api_key

    def generate(self, prompt: str, output_path: str, size: str = "1024x1792") -> str:
        """
        使用DALL-E生成图片

        Args:
            prompt: 图片描述
            output_path: 输出路径
            size: 图片尺寸（竖屏9:16推荐1024x1792）

        Returns:
            生成的图片路径
        """
        # TODO: 实现DALL-E集成
        raise NotImplementedError("DALL-E集成待实现")


class StableDiffusionGenerator(ImageGenerator):
    """Stable Diffusion图片生成器（预留）"""

    def __init__(self, api_url: str = "http://localhost:7860"):
        super().__init__()
        self.api_url = api_url

    def generate(
        self,
        prompt: str,
        negative_prompt: str = "",
        output_path: str = "output.png",
        width: int = 768,
        height: int = 1344,
        steps: int = 20,
        cfg_scale: float = 7.5
    ) -> str:
        """
        使用Stable Diffusion生成图片

        Args:
            prompt: 图片描述
            negative_prompt: 负面提示词
            output_path: 输出路径
            width: 宽度（竖屏推荐768x1344）
            height: 高度
            steps: 推理步数
            cfg_scale: CFG量表

        Returns:
            生成的图片路径
        """
        # TODO: 实现Stable Diffusion集成
        raise NotImplementedError("Stable Diffusion集成待实现")