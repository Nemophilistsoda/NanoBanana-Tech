# NanoBanana Tech 🍌

**论文 Method 图生成工具** - 基于 AI 生图模型

将论文/研究想法自动规划为结构化的 Method 图，并调用 AI 生成高质量科学信息图。

## ✨ 特性

- 📝 **智能规划**: 分析论文内容，自动生成 4+ 张 Method 图规划
- 🎨 **Nature 风格**: 纯白背景、矢量风、扁平化、科学期刊风格
- 🔤 **文字清晰**: 强制水平文字、无乱码、无透视、无弯曲
- 📊 **结构化输出**: JSON 规划 + Manifest 记录
- 🛠️ **CLI 工具**: 三个命令覆盖完整工作流

## 🚀 快速开始

### 1. 创建 Conda 环境

```bash
cd nano-tech-open-source
conda env create -f environment.yml
conda activate nanotech
```

### 2. 安装包

```bash
pip install -e .
```

### 3. 配置 API Key

```bash
cp config.example.json config.json
# 编辑 config.json，填入你的 API Key
```

### 4. 使用

```bash
# 规划 Method 图
nbt plan --input paper.md --out plan.json

# 批量生成图片
nbt render --plan plan.json

# 直接生成单张图片
nbt prompt --text "A clean pipeline diagram showing data flow"
```

## 📖 命令详解

### `nbt plan` - 规划 Method 图

分析论文/研究想法，生成结构化的图表规划 JSON。

```bash
nbt plan --input <文件路径> [--config config.json] [--out plan.json]

# 示例
nbt plan -i paper.md -o plan.json
nbt plan -i idea.txt -c my_config.json

# 验证已有规划文件
nbt plan --input plan.json --validate-only
```

**输出 JSON 结构:**
```json
{
  "paper": {
    "title": "论文标题",
    "one_sentence_summary": "一句话总结",
    "method_keypoints": ["要点1", "要点2"],
    "assumptions": ["假设1"]
  },
  "figures": [
    {
      "figure_id": "Fig1",
      "category": "overall_pipeline",
      "goal": "展示整体流程",
      "prompt_image": "生成提示词...",
      ...
    }
  ]
}
```

### `nbt render` - 批量生成图片

根据规划 JSON 批量调用 AI 模型生成图片。

```bash
nbt render --plan <规划文件> [--config config.json] [--output-dir ./output]

# 示例
nbt render -p plan.json
nbt render -p plan.json -o ./my_figures
nbt render -p plan.json -f Fig1  # 只生成 Fig1
```

### `nbt prompt` - 单图生成

直接输入提示词生成单张图片，适合快速测试。

```bash
nbt prompt --text <提示词> [--config config.json] [--output filename.png]

# 示例
nbt prompt -t "A clean pipeline diagram with blue arrows"
nbt prompt -t "科学信息图" -o my_figure.png
nbt prompt -t "..." --no-style  # 不添加风格后缀
```

## ⚙️ 配置文件

`config.json` 结构:

```json
{
    "api": {
        "api_key": "YOUR_API_KEY_HERE",
        "base_url": "YOUR_API_BASE_URL_HERE",
        "plan_model": "gemini-3-flash-preview",
        "image_model": "gemini-3-pro-image-preview"
    },
    "output": {
        "output_dir": "./output",
        "image_format": "png",
        "save_manifest": true
    },
    "generation": {
        "default_size": "2048x2048",
        "quality": 95,
        "timeout": 180
    },
    "style": {
        "theme": "nature_white_vector",
        "language": "en",
        "font_hint": "sans-serif"
    }
}
```

## 🎨 图表类别

规划器会自动生成以下类别的图表:

| 类别 | 说明 | 必需 |
|------|------|------|
| `overall_pipeline` | 整体方法流程图 | ✅ |
| `architecture_detail` | 关键模块/组件细节 | ✅ |
| `algorithm_pseudocode` | 算法流程（推荐流程图而非伪代码） | ✅ |
| `data_processing` | 数据流和处理步骤 | ✅ |
| `loss_objective` | 损失函数可视化 | ❌ |

## 🎯 Prompt 组装器

工具内置了 **Prompt Builder**，自动为每张图添加标准化的风格前缀：

### 固定风格前缀（自动添加）

```
Create a publication-quality scientific infographic in a top-tier journal visual style
(Nature Energy / Nature Communications / ACS Catalysis).
Ultra-high resolution. Pure white background. Clean vector illustration (no photorealism).
Crisp vector edges, thin consistent strokes, flat design.
Colorful scientific palette (teal, emerald, sky blue, coral, soft orange, light purple).
TEXT REQUIREMENTS (CRITICAL):
- All text perfectly horizontal, flat, and crisp.
- No warped text, no perspective distortion, no curved labels.
- No decorative fonts, use modern sans-serif.
```

### 布局模板

根据图表类别自动选择布局：

| 类别 | 默认布局 | 描述 |
|------|----------|------|
| `overall_pipeline` | `horizontal_pipeline` | 左到右流程，箭头一致 |
| `architecture_detail` | `split_panel` | 左右分栏 |
| `algorithm_pseudocode` | `flowchart` | 标准流程图，避免大段文字 |
| `data_processing` | `two_row` | 两行布局 |
| `loss_objective` | `card_grid` | 卡片网格 |

### 编程接口

```python
from nanobanana_tech.core import PromptBuilder, build_prompt, FigureCategory

# 快速构建
prompt = build_prompt(
    category=FigureCategory.OVERALL_PIPELINE,
    goal="展示 SEPER-VRAG 完整流程",
    must_include=["查询输入", "证据检索", "评分", "融合", "输出"],
    chinese_labels=["查询", "检索", "评分", "验证", "融合", "输出"],
)

# 或使用 Builder
builder = PromptBuilder()
prompt = builder.build_from_spec(figure_spec_dict)
```

## 🔤 文字乱码问题

AI 生图常见的文字问题及解决策略:

### 问题
- 文字扭曲/透视
- 乱码/不可读
- 文字旋转/弯曲

### 解决策略（已内置）

1. **最小化文字**: 每个标签 ≤6 个词
2. **强制水平**: 所有文字必须水平排列
3. **编号+图注**: 复杂内容用编号，详细说明放图注
4. **负面提示词**: 自动添加 "no garbled text, no rotated text, no curved text"
5. **算法图优化**: 避免大段伪代码，改用流程图+编号步骤

### 如果仍有问题

1. 简化提示词中的文字要求
2. 使用英文标签（中文更容易乱码）
3. **后处理叠字**（推荐）: 用 Pillow 叠加清晰文字层

## 🖼️ 后处理叠字策略（推荐）

**默认工作流**: 先走纯生图，如果文字不清晰再后处理。

当 AI 生成的文字不够清晰时，推荐使用 Pillow 后处理叠加文字：

### 原理

1. AI 生图时让模型留出文字区域（或生成占位符）
2. 用 Python 脚本在指定位置叠加清晰的矢量文字

### 示例代码

```python
from PIL import Image, ImageDraw, ImageFont

def overlay_text(image_path: str, labels: list[dict], output_path: str):
    """
    在图片上叠加清晰文字

    Args:
        image_path: 原图路径
        labels: [{"text": "标签", "x": 100, "y": 200, "size": 24, "color": "#333"}]
        output_path: 输出路径
    """
    img = Image.open(image_path)
    draw = ImageDraw.Draw(img)

    for label in labels:
        # 使用系统中文字体
        try:
            font = ImageFont.truetype("msyh.ttc", label.get("size", 24))  # 微软雅黑
        except:
            font = ImageFont.truetype("simhei.ttf", label.get("size", 24))  # 黑体

        draw.text(
            (label["x"], label["y"]),
            label["text"],
            font=font,
            fill=label.get("color", "#333333")
        )

    img.save(output_path)

# 使用示例
labels = [
    {"text": "输入", "x": 50, "y": 100, "size": 28, "color": "#2d3748"},
    {"text": "编码器", "x": 200, "y": 100, "size": 28, "color": "#2d3748"},
    {"text": "融合", "x": 350, "y": 100, "size": 28, "color": "#2d3748"},
    {"text": "输出", "x": 500, "y": 100, "size": 28, "color": "#2d3748"},
]
overlay_text("fig1.png", labels, "fig1_final.png")
```

### 最佳实践

1. **Prompt 中预留空间**: 在 prompt 中说明 "leave space for labels at positions..."
2. **使用英文生图 + 中文叠字**: 让 AI 生成英文标签，后处理替换为中文
3. **保持字体一致**: 全图使用同一字体、字号、颜色
4. **对齐基准线**: 同一行的标签 y 坐标保持一致

## 📁 输出目录结构

```
output/
├── fig1_overall_pipeline.png
├── fig2_architecture_detail.png
├── fig3_algorithm_pseudocode.png
├── fig4_data_processing.png
└── manifest.json
```

`manifest.json` 记录每张图的生成信息:
```json
{
  "entries": [
    {
      "filename": "fig1_overall_pipeline.png",
      "figure_id": "Fig1",
      "prompt": "...",
      "model": "AI_MODEL_NAME",
      "timestamp": "TIMESTAMP",
      "status": "success"
    }
  ]
}
```

## 🧪 运行测试

```bash
cd nano-tech-open-source
pytest tests/ -v
```

## 📋 依赖

- Python >= 3.10
- requests
- pydantic >= 2.0
- rich
- click
- pillow
- pyyaml
- tqdm

## 🤝 贡献

欢迎提交 Issue 和 PR！

## 🌐 Web 界面（新增）

除了 CLI 工具，现在还提供了科技感 AI 风格的 Web 界面！

### 安装 Web 依赖

```bash
pip install -r requirements-web.txt
```

### 启动 Web 服务

```bash
python run_web.py
```

然后访问 http://localhost:8000 即可使用。

### Web 功能

1. **传统4种图生成**
   - 上传文档（TXT/MD/PDF）
   - 自动规划生成 Pipeline、Architecture、Algorithm、Data Processing 四种图

2. **Methodology 风格选择**（7种风格）
   - 范式转变图 - 新旧方案对比
   - 系统框架图 - 多层架构展示
   - 深度学习架构图 - 神经网络结构
   - 多代理系统图 - Agent协作
   - 双路径路由图 - 决策框架
   - 评估方法论图 - 系统评估流程
   - 医学影像AI图 - 医学AI架构

### API 端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `POST /api/upload` | 上传文档 |
| `GET /api/methodology/styles` | 获取7种风格列表 |
| `POST /api/traditional/generate` | 生成传统4种图 |
| `POST /api/methodology/generate` | 生成Methodology图 |
| `GET /api/tasks/{task_id}` | 查询任务进度 |

## 📄 License

MIT License