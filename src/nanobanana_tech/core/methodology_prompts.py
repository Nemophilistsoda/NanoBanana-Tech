"""
Methodology风格提示词管理模块

从 doc/Feature_Prompt.md 提取的7种风格定义
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class MethodologyStyle:
    """Methodology风格定义"""
    id: str
    name_en: str
    name_zh: str
    description: str
    base_prompt: str
    color_palette: List[str]
    recommended_size: str
    best_for: List[str]


# 从 Feature_Prompt.md 提取的7种风格
METHODOLOGY_STYLES: Dict[str, MethodologyStyle] = {
    "paradigm_shift": MethodologyStyle(
        id="paradigm_shift",
        name_en="Paradigm Shift",
        name_zh="范式转变图",
        description="横向布局的科研流程对比图，采用左右对比结构，展示传统方法到新方法的转变",
        base_prompt="""A clean, high-resolution, publication-quality scientific diagram in vector style for a robotics/AI research paper (NeurIPS/ICRA style), white background, landscape orientation, sharp edges, accurate text rendering, no overlapping labels, 4K capable.

The figure compares Traditional approach vs AI-Enhanced/New approach with a left-to-right paradigm shift.

Left side (blue tones): "Traditional Paradigm" showing existing methods, conventional processing pipeline, established algorithms and techniques.

Center: thick bidirectional blue arrow labeled "Paradigm Shift / Integration".

Right side (orange/red tones): "New/AI-Enhanced Paradigm" showing innovative methods, data-driven learning, with both advantages and challenges clearly marked.

Use sans-serif font (Arial-like), black text, bold titles, clear legible labels. Professional, balanced composition, precise alignment, infographic style, no artifacts.""",
        color_palette=["#E3F2FD", "#FF7043", "#A5D6A7", "#CE93D8"],
        recommended_size="2560x1440",
        best_for=["技术对比", "新旧方案对比", "范式转变展示", "方法演进"]
    ),

    "coupled_framework": MethodologyStyle(
        id="coupled_framework",
        name_en="Coupled System Framework",
        name_zh="系统框架图",
        description="纵向分层布局的科研框架图，从上到下展示多层级系统架构和控制策略",
        base_prompt="""A high-resolution, publication-quality scientific framework diagram for a control systems/engineering research paper (IEEE style), clean white background, vertical layered composition from top to bottom with downward gray arrows connecting sections, vector illustration style, sharp lines, legible sans-serif font.

The figure shows a multi-layer framework with clear step progression:

Top section (yellow border): "Study Framework" with system model components, showing multiple side-by-side sub-modules for study system, mechanism analysis, and performance metrics.

Middle section: "Progressive Strategy Development" with problem formulation, control architecture flowchart branching to different approaches, and parameter adaptation visualization.

Bottom section: "Validation & Results" with state estimation, robustness testing, and performance comparison.

Use factual scientific accuracy, precise proportions, clear labels on all components, bold step titles, infographic style suitable for IEEE Transactions.""",
        color_palette=["#FFF9C4", "#A5D6A7", "#90CAF9", "#FFAB91"],
        recommended_size="2048x2560",
        best_for=["系统框架", "多层架构", "控制系统", "工程方法论"]
    ),

    "rssg_architecture": MethodologyStyle(
        id="rssg_architecture",
        name_en="Deep Learning Architecture",
        name_zh="深度学习架构图",
        description="横向多层神经网络架构图，展示深度学习模块的详细结构和数据流",
        base_prompt="""Create a high-resolution, publication-quality technical diagram of a deep learning neural network architecture for image/signal processing, in clean vector style suitable for CVPR or NeurIPS paper, white background, landscape orientation, sharp lines, perfectly legible sans-serif font, accurate mathematical symbols rendered correctly.

The overall network flows left to right: Input tensor → Feature Extraction (Conv blocks) → Main Processing Module (stacked residual/attention blocks) → Reconstruction/Output.

Show detailed sub-module expansions below the main flow, including:
- Block internal structure with LayerNorm, Conv layers, activation functions
- Attention mechanisms with multi-head or channel attention
- Skip connections and residual paths clearly marked

Include legend showing color codes: blue for processing blocks, orange for attention modules, green for data flow arrows, symbols for addition/multiplication operations.

Precise arrows with direction, label all operations with dimensions (H×W×C format).""",
        color_palette=["#BBDEFB", "#FFCC80", "#C8E6C9", "#E1BEE7"],
        recommended_size="2560x1440",
        best_for=["神经网络架构", "深度学习模型", "图像处理流程", "特征提取网络"]
    ),

    "multi_agent": MethodologyStyle(
        id="multi_agent",
        name_en="Multi-Agent System",
        name_zh="多代理系统图",
        description="多代理协作架构图，展示Agent间的交互、知识图谱和信息流动",
        base_prompt="""A high-resolution, publication-quality conceptual diagram for an AI research paper on multi-agent systems with knowledge/insight graphs (NeurIPS/ICLR style), clean white background with light gray dashed outer border.

Show the multi-agent collaboration architecture:

Central area: Large circular "Knowledge/Insight Graph" with interconnected nodes (green circles for insights, blue for queries). Upward traversal arrows leading to "Distilled Knowledge" stack.

Agent System: Multiple agent nodes with distinct icons (different roles like Coordinator, Thinker, Executor), connected by iteration loop arrows. Show Environment Feedback mechanism with success/cost metrics.

Memory & Learning: "Memory Augmentation" module with update arrows, "Trajectory Condensation" for experience extraction, forming closed learning loop.

Include legend explaining node types (colors) and arrow meanings (forward process, feedback, update). Use consistent icon style throughout.""",
        color_palette=["#A5D6A7", "#90CAF9", "#CE93D8", "#FFAB91"],
        recommended_size="2048x2048",
        best_for=["多代理系统", "知识图谱", "协作AI", "强化学习架构"]
    ),

    "atlas_routing": MethodologyStyle(
        id="atlas_routing",
        name_en="Dual-Path Routing Framework",
        name_zh="双路径路由图",
        description="展示双路径（如Training-Free和RL-Driven）的路由/决策框架",
        base_prompt="""A high-resolution, publication-quality overview figure for an AI research paper on routing/selection systems (NeurIPS style), clean white background, landscape orientation.

Two main vertical paths separated by dashed vertical line:

Left path titled "Path A (e.g., Training-Free/Rule-Based)":
- Step 1: Input representation with embedding visualization
- Step 2: Clustering or categorization with colored regions
- Step 3: Dynamic selection with decision criteria

Right path titled "Path B (e.g., Learning-Based/RL-Driven)":
- Step 1: Initialization with state formulation
- Step 2: Multi-step reasoning loop with policy model and action pool
- Step 3: Policy update with reward signal and optimization

Bottom section: Performance comparison table and analysis charts (bar charts for metrics, line plots for training curves).

Use precise arrows, mathematical notations where appropriate, bold titles, small precise annotations.""",
        color_palette=["#E3F2FD", "#FFCC80", "#CE93D8", "#B0BEC5"],
        recommended_size="2560x1440",
        best_for=["路由系统", "模型选择", "决策框架", "双路径对比"]
    ),

    "environmental_assessment": MethodologyStyle(
        id="environmental_assessment",
        name_en="Assessment Methodology Framework",
        name_zh="评估方法论图",
        description="纵向分层的方法论框架图，适用于环境科学、社会科学等领域的系统性评估",
        base_prompt="""A high-resolution, publication-quality methodological framework diagram for research paper (suitable for environmental/social science journals), clean white background, vertical layered composition.

Four main sections with colored header bars from top to bottom:

Step 1 (top): "Problem Identification" with icons for data collection, documentation review, area comparison, and system type classification.

Step 2: "Phenomenon Characterization" with central map/visualization showing different categories or regions, labeled with classification criteria.

Step 3 (side branch): "Data Acquisition & Analysis" showing vertical flow: Field research → Data collection tools (icons) → Sample processing → Information analysis → Data aggregation.

Step 4 (bottom): "Linkage Analysis" with tree structure showing indicator development, modeling approach (e.g., DPSIR, SEM), and causal links visualization.

Use consistent color tones for headers (green recommended for environmental topics), clear icons for instruments/methods, downward flow arrows between sections.""",
        color_palette=["#A5D6A7", "#FFAB91", "#B0BEC5", "#81D4FA"],
        recommended_size="2048x2560",
        best_for=["环境科学", "方法论框架", "评估流程", "系统分析"]
    ),

    "semc_medical": MethodologyStyle(
        id="semc_medical",
        name_en="Medical AI Dual-Architecture",
        name_zh="医学影像AI图",
        description="医学图像AI双框架复合图，展示诊断识别和图像重建/增强的架构",
        base_prompt="""A high-resolution, publication-quality medical AI architecture diagram (MICCAI/IEEE TMI style), clean white background, dual-module composition.

Top half: "Recognition/Classification Network"
- Input: Medical image (ultrasound/CT/MRI sample)
- Feature extraction backbone (ResBlocks or similar)
- Semantic-Structure Fusion module with compression-expansion and multi-context attention
- Classification head with expert routing or ensemble mechanism
- Include loss function visualization (contrastive, CE)

Bottom half: "Reconstruction/Enhancement Network (GAN-based)"
- Generator architecture with skip connections and residual blocks
- Multi-scale attention mechanisms for cross-modality fusion
- Discriminator for adversarial training
- Loss components (adversarial, perceptual, L1)

Detailed sub-module expansions showing internal structure of key blocks (attention mechanisms, fusion modules).

Include color legend for different component types. Use soft medical palette, precise medical imaging icons.""",
        color_palette=["#EEF4E6", "#F6C198", "#A9DDDD", "#DBDBFF"],
        recommended_size="2560x1800",
        best_for=["医学影像", "GAN架构", "多模态融合", "诊断AI"]
    ),
}


class MethodologyPromptService:
    """Methodology风格提示词服务"""

    @staticmethod
    def get_all_styles() -> List[MethodologyStyle]:
        """获取所有风格"""
        return list(METHODOLOGY_STYLES.values())

    @staticmethod
    def get_style(style_id: str) -> MethodologyStyle:
        """获取指定风格"""
        if style_id not in METHODOLOGY_STYLES:
            available = ", ".join(METHODOLOGY_STYLES.keys())
            raise ValueError(f"未知的风格: {style_id}。可用风格: {available}")
        return METHODOLOGY_STYLES[style_id]

    @staticmethod
    def get_style_info(style_id: str) -> dict:
        """获取风格信息（用于API响应）"""
        style = MethodologyPromptService.get_style(style_id)
        return {
            "id": style.id,
            "name_en": style.name_en,
            "name_zh": style.name_zh,
            "description": style.description,
            "best_for": style.best_for,
            "recommended_size": style.recommended_size,
            "color_palette": style.color_palette,
        }

    @staticmethod
    def build_prompt(
        style_id: str,
        document_content: str,
        custom_options: Optional[dict] = None
    ) -> str:
        """
        结合文档内容和风格构建最终提示词

        Args:
            style_id: 风格ID
            document_content: 文档内容
            custom_options: 自定义选项（color_palette, size等）

        Returns:
            完整的图像生成提示词
        """
        style = MethodologyPromptService.get_style(style_id)

        # 截取文档内容（避免过长）
        doc_summary = document_content[:3000]
        if len(document_content) > 3000:
            doc_summary += "\n[Content truncated...]"

        # 构建增强提示词
        enhanced_prompt = f"""{style.base_prompt}

IMPORTANT: Adapt the above template to visualize the following research content. Extract key concepts, methods, and flow from the content and map them to the visual structure described above.

---RESEARCH CONTENT---
{doc_summary}
---END CONTENT---

Key requirements:
1. Replace generic labels with specific terms extracted from the research content
2. Maintain the visual style, layout structure, and color scheme described above
3. Ensure all text is perfectly horizontal, clear, and legible
4. Use the specified color palette: {', '.join(style.color_palette)}
5. Keep labels concise (max 6 words per label)
6. Use modern sans-serif font throughout
"""

        # 应用自定义选项
        if custom_options:
            if custom_options.get('color_palette'):
                new_palette = ', '.join(custom_options['color_palette'])
                enhanced_prompt = enhanced_prompt.replace(
                    ', '.join(style.color_palette),
                    new_palette
                )

        return enhanced_prompt
