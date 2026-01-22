"""Nano Banana Pro Prompt 组装器 - 基于两阶段方法（架构师 + 渲染器）"""

from typing import List, Optional, Dict
from dataclasses import dataclass, field
from enum import Enum

from ..schemas import FigureCategory


# ============================================================================
# 布局类型（基于 BetterWay2GeneratePics.md）
# ============================================================================

class LayoutType(str, Enum):
    """布局原型 - 来自视觉架构师"""
    LINEAR_PIPELINE = "linear_pipeline"
    CYCLIC_ITERATIVE = "cyclic_iterative"
    HIERARCHICAL_STACK = "hierarchical_stack"
    PARALLEL_DUAL_STREAM = "parallel_dual_stream"
    CENTRAL_HUB = "central_hub"


# ============================================================================
# 渲染器风格前缀（Step 2）
# ============================================================================

RENDERER_STYLE_PREFIX = """**Style Reference & Execution Instructions:**

1.  **Art Style (Visio/Illustrator Aesthetic):**
    Generate a **professional academic architecture diagram** suitable for a top-tier computer science paper (CVPR/NeurIPS/Nature).
    * **Visuals:** Flat vector graphics, distinct geometric shapes, clean thin outlines, and soft pastel fills.
    * **Layout:** Strictly follow the spatial arrangement defined below.
    * **Vibe:** Technical, precise, clean white background. NOT hand-drawn, NOT photorealistic, NOT 3D render, NO shadows/shading.

2.  **CRITICAL TEXT CONSTRAINTS (Read Carefully):**
    * **DO NOT render meta-labels:** Do not write words like "ZONE 1", "LAYOUT CONFIGURATION", "Container" inside the image.
    * **ONLY render "Key Text Labels":** Only text inside brackets listed under each zone should appear in the diagram.
    * **Font:** Use a clean, bold Sans-Serif font (like Roboto or Helvetica) for all labels.
    * **All text must be horizontal, crisp, and perfectly legible.**

3.  **Visual Schema Execution:**
    Translate the following structural blueprint into the final image:"""


NEGATIVE_PROMPT = """hand-drawn, photorealistic, 3D render, shadows, shading, heavy gradients, blurry, low resolution, watermark, signature, text errors, misspellings, warped text, curved text, rotated text, perspective distortion, cluttered, noisy, dark background, gray blocks"""


# ============================================================================
# 类别到布局的默认映射
# ============================================================================

CATEGORY_DEFAULT_LAYOUT = {
    FigureCategory.OVERALL_PIPELINE: LayoutType.LINEAR_PIPELINE,
    FigureCategory.ARCHITECTURE_DETAIL: LayoutType.CENTRAL_HUB,
    FigureCategory.ALGORITHM_PSEUDOCODE: LayoutType.CYCLIC_ITERATIVE,
    FigureCategory.DATA_PROCESSING: LayoutType.PARALLEL_DUAL_STREAM,
    FigureCategory.LOSS_OBJECTIVE: LayoutType.HIERARCHICAL_STACK,
}


# ============================================================================
# 布局描述模板
# ============================================================================

LAYOUT_DESCRIPTIONS = {
    LayoutType.LINEAR_PIPELINE: "Linear Pipeline (Left → Right horizontal flow with sequential processing stages)",
    LayoutType.CYCLIC_ITERATIVE: "Cyclic Iterative Process (Central feedback loop with input/output panels)",
    LayoutType.HIERARCHICAL_STACK: "Hierarchical Stack (Top → Bottom vertical layers)",
    LayoutType.PARALLEL_DUAL_STREAM: "Parallel Dual-Stream (Two horizontal streams converging at fusion)",
    LayoutType.CENTRAL_HUB: "Central Hub (Core module with radial connections to peripherals)",
}


# ============================================================================
# Prompt Builder
# ============================================================================

@dataclass
class ZoneSpec:
    """Zone 规格"""
    zone_id: int
    location: str
    label: str
    container: str
    visual_structure: str
    key_labels: List[str] = field(default_factory=list)


@dataclass
class FigureContent:
    """图表内容描述"""
    category: FigureCategory
    goal: str
    must_include: List[str]
    avoid: List[str]
    layout_type: Optional[LayoutType] = None
    zones: List[ZoneSpec] = field(default_factory=list)
    connections: List[str] = field(default_factory=list)
    color_palette: List[str] = field(default_factory=lambda: ["#E3F2FD", "#FF7043", "#A5D6A7", "#CE93D8"])


class PromptBuilder:
    """Nano Banana Pro Prompt 组装器 - 两阶段渲染器"""

    def __init__(self, language: str = "en"):
        self.language = language

    def build(self, content: FigureContent) -> str:
        """组装完整的渲染器 prompt"""
        parts = []

        # 1. 渲染器风格前缀
        parts.append(RENDERER_STYLE_PREFIX)
        parts.append("")
        parts.append("---BEGIN VISUAL SCHEMA---")
        parts.append("")

        # 2. 风格元指令
        parts.append("[Style & Meta-Instructions]")
        parts.append("High-fidelity scientific schematic, technical vector illustration, clean white background, distinct boundaries, academic textbook style. High resolution 4k, strictly 2D flat design.")
        parts.append("")

        # 3. 布局配置
        layout = content.layout_type or CATEGORY_DEFAULT_LAYOUT.get(
            content.category, LayoutType.LINEAR_PIPELINE
        )
        layout_desc = LAYOUT_DESCRIPTIONS.get(layout, "Linear Pipeline")
        colors = ", ".join(content.color_palette)
        
        parts.append("[LAYOUT CONFIGURATION]")
        parts.append(f"* **Selected Layout**: {layout_desc}")
        parts.append(f"* **Color Palette**: {colors}")
        parts.append("")

        # 4. Zones
        if content.zones:
            for zone in content.zones:
                parts.append(f"[ZONE {zone.zone_id}: {zone.location} - {zone.label}]")
                parts.append(f"* **Container**: {zone.container}")
                parts.append(f"* **Visual Structure**: {zone.visual_structure}")
                labels_str = ", ".join([f'"{l}"' for l in zone.key_labels])
                parts.append(f"* **Key Text Labels**: {labels_str}")
                parts.append("")
        else:
            # 从 must_include 自动生成 zones
            zones = self._auto_generate_zones(content.must_include, layout)
            for zone in zones:
                parts.append(zone)
            parts.append("")

        # 5. 连接
        parts.append("[CONNECTIONS]")
        if content.connections:
            for i, conn in enumerate(content.connections, 1):
                parts.append(f"{i}. {conn}")
        else:
            conns = self._auto_generate_connections(layout)
            for i, conn in enumerate(conns, 1):
                parts.append(f"{i}. {conn}")
        parts.append("")

        parts.append("---END VISUAL SCHEMA---")

        return "\n".join(parts)

    def _auto_generate_zones(self, must_include: List[str], layout: LayoutType) -> List[str]:
        """自动生成 zone 描述"""
        zones = []
        items = must_include[:5] if must_include else ["Input", "Process", "Output"]
        
        location_map = {
            LayoutType.LINEAR_PIPELINE: ["Left Panel", "Left-Center", "Center", "Right-Center", "Right Panel"],
            LayoutType.CYCLIC_ITERATIVE: ["Left Input", "Top Node", "Right Node", "Bottom Node", "Right Output"],
            LayoutType.HIERARCHICAL_STACK: ["Top Layer", "Upper-Mid", "Middle", "Lower-Mid", "Bottom"],
            LayoutType.PARALLEL_DUAL_STREAM: ["Top-Left", "Top-Right", "Bottom-Left", "Bottom-Right", "Fusion"],
            LayoutType.CENTRAL_HUB: ["Center Hub", "Top", "Right", "Bottom", "Left"],
        }
        
        locations = location_map.get(layout, location_map[LayoutType.LINEAR_PIPELINE])
        
        for i, item in enumerate(items):
            loc = locations[i] if i < len(locations) else f"Zone {i+1}"
            zone_text = f"""[ZONE {i+1}: {loc} - {item}]
* **Container**: Rounded rectangle with subtle fill
* **Visual Structure**: Icon representing "{item}" with clean geometric shapes
* **Key Text Labels**: "{item}" """
            zones.append(zone_text)
        
        return zones

    def _auto_generate_connections(self, layout: LayoutType) -> List[str]:
        """自动生成连接描述"""
        conn_map = {
            LayoutType.LINEAR_PIPELINE: [
                "Horizontal arrow from Zone 1 → Zone 2 (thin consistent stroke)",
                "Horizontal arrow from Zone 2 → Zone 3",
                "Horizontal arrow from Zone 3 → Zone 4",
                "All arrows same style, pointing right"
            ],
            LayoutType.CYCLIC_ITERATIVE: [
                "Arrow from Zone 1 (Input) to Zone 2",
                "Curved clockwise arrows: Zone 2 → Zone 3 → Zone 4 → Zone 2 (feedback loop)",
                "Arrow from loop to Zone 5 (Output)"
            ],
            LayoutType.HIERARCHICAL_STACK: [
                "Downward arrows connecting each layer sequentially",
                "All arrows vertical, same width"
            ],
            LayoutType.PARALLEL_DUAL_STREAM: [
                "Horizontal arrows in top stream: Zone 1 → Zone 2",
                "Horizontal arrows in bottom stream: Zone 3 → Zone 4",
                "Diagonal arrows from both streams converging to Zone 5"
            ],
            LayoutType.CENTRAL_HUB: [
                "Bidirectional arrows from Center to each peripheral",
                "All connections radial, consistent stroke width"
            ],
        }
        return conn_map.get(layout, conn_map[LayoutType.LINEAR_PIPELINE])

    def build_from_spec(self, spec: dict) -> str:
        """从 FigureSpec dict 构建 prompt"""
        # 解析 layout_type
        layout_str = spec.get("layout_type", "")
        layout = None
        if layout_str:
            try:
                layout = LayoutType(layout_str)
            except ValueError:
                pass

        # 解析 zones
        zones = []
        for z in spec.get("zones", []):
            zones.append(ZoneSpec(
                zone_id=z.get("zone_id", 0),
                location=z.get("location", ""),
                label=z.get("label", ""),
                container=z.get("container", "Rounded rectangle"),
                visual_structure=z.get("visual_structure", ""),
                key_labels=z.get("key_labels", []),
            ))

        # 解析 category
        cat_str = spec.get("category", "overall_pipeline")
        try:
            category = FigureCategory(cat_str)
        except ValueError:
            category = FigureCategory.OVERALL_PIPELINE

        content = FigureContent(
            category=category,
            goal=spec.get("goal", ""),
            must_include=spec.get("must_include", []),
            avoid=spec.get("avoid", []),
            layout_type=layout,
            zones=zones,
            connections=spec.get("connections", []),
            color_palette=spec.get("color_palette", ["#E3F2FD", "#FF7043", "#A5D6A7", "#CE93D8"]),
        )

        return self.build(content)

    @staticmethod
    def get_negative_prompt() -> str:
        return NEGATIVE_PROMPT

    @staticmethod
    def get_style_prefix() -> str:
        return RENDERER_STYLE_PREFIX


# ============================================================================
# 便捷函数
# ============================================================================

def build_prompt(
    category: FigureCategory,
    goal: str,
    must_include: List[str],
    chinese_labels: Optional[List[str]] = None,
    avoid: Optional[List[str]] = None,
    layout: Optional[LayoutType] = None,
) -> str:
    """便捷函数：快速构建 prompt"""
    builder = PromptBuilder()
    content = FigureContent(
        category=category,
        goal=goal,
        must_include=must_include,
        avoid=avoid or [],
        layout_type=layout,
    )
    return builder.build(content)


def enhance_existing_prompt(original_prompt: str) -> str:
    """增强已有的 prompt"""
    if "Style Reference & Execution Instructions" in original_prompt:
        return original_prompt
    if "VISUAL SCHEMA" in original_prompt:
        return f"{RENDERER_STYLE_PREFIX}\n\n{original_prompt}"
    return f"{RENDERER_STYLE_PREFIX}\n\n---BEGIN VISUAL SCHEMA---\n\n{original_prompt}\n\n---END VISUAL SCHEMA---"


# 向后兼容
STYLE_PREFIX = RENDERER_STYLE_PREFIX
