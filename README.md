# 抖音自动视频生成管道

> 🎬 一款基于Python的全自动抖音短视频生成工具，支持从热门话题发现、脚本生成、TTS配音、字幕制作到视频合成的完整流程。

## 💡 项目灵感

本项目灵感来源于 GitHub 上的多个 YouTube Shorts 自动化项目，核心架构借鉴了以下开源项目：

| 项目 | 地址 | 灵感点 |
|------|------|--------|
| AutoShorts | 搜索 `auto youtube shorts ai generate` | AI 生成短视频的整体流程 |
| Fully Automated YouTube Shorts Pipeline | n8n + AI agents + FFmpeg | 自动发现热门趋势 → 生成脚本 → 创建视频的完整流水线 |
| Auto YouTube Shorts with AI | AI 生成话题、脚本、图片、TTS、渲染、上传 | 自改进反馈循环 |
| YouTube Shorts Auto-post | 端到端自动化发布 | 批量生成+自动上传 |

**核心思路：** 将 YouTube Shorts 的自动化内容生成流水线移植到抖音生态，主要改动：
- 📐 竖屏 9:16（1080×1920）适配抖音
- 🗣️ 中文 TTS 配音（edge-tts，微软免费接口）
- 🔥 话题源改为微博热搜（更贴近国内热点）
- 🔧 LLM 支持国内 API 供应商（OpenAI 兼容接口）
- 📝 中文字幕样式优化（白字黑描边，底部居中）

## 功能特性

- **话题发现**：自动从微博热搜、抖音热搜获取热门话题，支持自定义话题库
- **脚本生成**：调用LLM API生成15-60秒的抖音风格短视频脚本
- **TTS配音**：使用Microsoft Edge TTS生成自然流畅的中文语音（免费）
- **字幕制作**：自动生成SRT字幕文件，抖音风格（白色文字、黑色描边）
- **视频合成**：MoviePy驱动的专业视频合成，支持9:16竖屏输出
- **批量生成**：支持一次生成多个视频，适合内容矩阵运营

## 系统要求

- Python 3.10+
- ffmpeg（视频处理依赖）
- 网络连接（用于API调用和话题抓取）

## 安装步骤

### 1. 克隆项目

```bash
git clone https://github.com/santbabaq-ops/douyin-auto-pipeline.git
cd douyin-auto-pipeline
```

### 2. 创建虚拟环境（推荐）

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate   # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 安装ffmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
下载 [ffmpeg](https://ffmpeg.org/download.html) 并添加到系统PATH

### 5. 配置API

编辑 `config.yaml` 文件，配置你的LLM API：

```yaml
llm:
  base_url: "https://api.openai.com/v1"  # 或你的自定义API端点
  api_key: "your-api-key-here"
  model: "gpt-3.5-turbo"  # 或你使用的模型
```

## 使用方法

### 基本用法

```bash
# 生成单个视频（随机话题）
python main.py generate

# 生成5个视频
python main.py generate --count 5

# 指定话题生成
python main.py generate --topic 科技

# 组合使用
python main.py generate --count 3 --topic 美食 -v
```

### 查看热门话题

```bash
python main.py list-topics
```

### 预览脚本

```bash
# 预览指定话题的脚本（用于调试）
python main.py preview-script --topic 健身
```

### CLI帮助

```bash
# 查看所有可用命令
python main.py --help

# 查看生成命令的详细帮助
python main.py generate --help
```

## 配置说明

### 完整配置项

```yaml
# LLM配置
llm:
  base_url: "https://api.new-shrimp.icu/v1"  # API端点
  api_key: "your-key"                         # API密钥
  model: "MiniMax-M2.7"                       # 模型名称
  timeout: 120                                # 超时时间
  min_duration: 15                            # 最短视频时长
  max_duration: 60                             # 最长视频时长

# TTS配置
tts:
  voice: "zh-CN-XiaoxiaoNeural"               # 语音名称
  rate: "0%"                                  # 语速
  pitch: "0%"                                 # 音调

# 视频配置
video:
  width: 1080                                 # 视频宽度
  height: 1920                                # 视频高度
  fps: 30                                     # 帧率
  bitrate: "8M"                               # 码率
  subtitle:
    color: "white"                            # 字幕颜色
    font_size: 60                             # 字体大小
    position: 0.15                            # 位置（底部15%）
    stroke_color: "black"                     # 描边颜色
    stroke_width: 3                          # 描边宽度

# 话题来源
topics:
  source: "weibo"                             # weibo/douyin/custom
  custom_topics:                              # 自定义话题列表
    - 科技
    - 美食
    - 旅游
```

### 支持的Edge TTS中文语音

| 语音名称 | 性别 | 风格 |
|---------|------|------|
| zh-CN-XiaoxiaoNeural | 女 | 温柔自然 |
| zh-CN-YunxiNeural | 男 | 活泼自然 |
| zh-CN-YunyangNeural | 男 | 新闻播报 |
| zh-CN-liaoning-XiaobaiNeural | 女 | 东北口音 |

## 输出示例

生成的视频保存在 `output/` 目录：

```
output/
├── video_1.mp4    # 最终视频
├── video_2.mp4
└── ...
```

## 项目结构

```
douyin-auto-pipeline/
├── main.py              # CLI入口
├── config.yaml          # 配置文件
├── requirements.txt     # 依赖列表
├── README.md            # 说明文档
├── src/
│   ├── __init__.py      # 模块初始化
│   ├── topics.py        # 话题发现
│   ├── script.py        # 脚本生成
│   ├── tts.py           # TTS配音
│   ├── subtitles.py     # 字幕制作
│   ├── video.py        # 视频合成
│   └── images.py        # 图片生成
└── output/              # 输出目录
```

## 常见问题

### 1. 视频合成失败

确保已安装ffmpeg：
```bash
ffmpeg -version
```

### 2. TTS生成无声

检查音频文件是否存在，或尝试更新edge-tts：
```bash
pip install --upgrade edge-tts
```

### 3. 字幕字体显示异常

字幕需要系统安装黑体字体（SimHei）。Linux用户：
```bash
sudo apt install fonts-wqy-microhei  # Ubuntu
```

### 4. API调用失败

- 检查网络连接
- 确认API密钥有效
- 确认API端点可访问

## 扩展开发

### 集成自定义LLM

修改 `config.yaml` 中的 `llm.base_url` 为你的API端点，支持OpenAI兼容接口。

### 集成AI图片生成

编辑 `src/images.py`，启用 `DalleImageGenerator` 或 `StableDiffusionGenerator` 类。

### 修改字幕样式

编辑 `config.yaml` 中的 `video.subtitle` 部分，或修改 `src/video.py` 中的样式参数。

## 免责声明

本工具仅供学习和研究使用。请遵守各平台的使用条款和社区准则，不要用于发布垃圾内容或任何违规用途。

## License

MIT License