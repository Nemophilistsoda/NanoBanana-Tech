"""Method 图规划器 - 调用 plan_model 生成结构化 JSON"""

import json
import re
import sys
from pathlib import Path
from typing import Optional

import requests
from rich.console import Console

from .config import NanoBananaConfig
from .prompt_builder import PromptBuilder, enhance_existing_prompt
from ..schemas import MethodPlan, FigureCategory

console = Console()

# ============================================================================
# Planner System Prompt - 视觉架构师（两阶段方法 Step 1）
# ============================================================================

PLANNER_SYSTEM_PROMPT = """# Role
You are a **Visual Architect** for CVPR/NeurIPS/Nature top-tier journals. Your core ability is to transform abstract paper logic into **concrete, structured, geometric visual instructions**.

# Objective
Read the provided paper content and output a **JSON plan** containing [VISUAL SCHEMA] for each figure. This schema will be sent directly to an AI drawing model, so you must use **hard physical descriptions**.

# Phase 1: Layout Strategy Selector
Before generating the schema, analyze the paper logic and select the most suitable layout from these **layout prototypes**:
1. **linear_pipeline**: Left→Right flow (for Data Processing, Encoding-Decoding)
2. **cyclic_iterative**: Center with circular arrows (for Optimization, RL, Feedback Loops)
3. **hierarchical_stack**: Top→Bottom stacking (for Multiscale features, Tree structures)
4. **parallel_dual_stream**: Top-bottom parallel dual streams (for Multi-modal fusion, Contrastive Learning)
5. **central_hub**: One core module connecting surrounding components (for Agent-Environment, Knowledge Graphs)

# Phase 2: Schema Generation Rules
1. **Dynamic Zoning**: Define 3-5 physical zones based on the selected layout
2. **Internal Visualization**: Define "objects" inside each zone (Icons, Grids, Shapes) - NO abstract concepts
3. **Explicit Connections**: Describe arrows explicitly: "Arrow from Zone X to Zone Y"

# OUTPUT FORMAT (STRICT JSON)
Output ONLY valid JSON - NO markdown, NO explanations:

{
  "paper": {
    "title": "string",
    "one_sentence_summary": "string",
    "method_keypoints": ["string"],
    "assumptions": ["string"]
  },
  "figures": [
    {
      "figure_id": "Fig1",
      "category": "overall_pipeline|architecture_detail|algorithm_pseudocode|data_processing|loss_objective",
      "layout_type": "linear_pipeline|cyclic_iterative|hierarchical_stack|parallel_dual_stream|central_hub",
      "paper_anchor": "Section X.X",
      "placement_suggestion": "After introduction",
      "goal": "What this figure explains",
      "zones": [
        {
          "zone_id": 1,
          "location": "Left Panel",
          "label": "Input Module",
          "container": "Rounded rectangle with document icon",
          "visual_structure": "Stack of document pages with text lines",
          "key_labels": ["Input", "Data"]
        }
      ],
      "connections": [
        "Horizontal arrow from Zone 1 to Zone 2 (thin teal stroke)",
        "Curved feedback arrow from Zone 3 back to Zone 2"
      ],
      "color_palette": ["#E3F2FD", "#FF7043", "#A5D6A7", "#CE93D8"],
      "must_include": ["Module A", "Module B", "Connection X"],
      "avoid": ["Complex formulas", "Too much text"],
      "caption_zh": "中文图注",
      "caption_en": "English caption",
      "render": {
        "size": "2560x1440",
        "n_images": 1
      }
    }
  ]
}

# CRITICAL RULES FOR FIGURES
1. Generate AT LEAST 4 figures: overall_pipeline, architecture_detail, algorithm_pseudocode, data_processing
2. Each figure must have 3-5 zones with concrete visual descriptions
3. Use professional pastel colors: Azure Blue #E3F2FD, Coral Orange #FF7043, Mint Green #A5D6A7, Soft Purple #CE93D8
4. All text labels must be SHORT (≤6 words) and will be rendered HORIZONTALLY
5. For algorithm figures: Use flowchart with numbered steps, NOT pseudocode text blocks
6. Size: Use 2560x1440 for pipeline/horizontal layouts, 2048x2048 for others

OUTPUT ONLY THE JSON. NO OTHER TEXT."""


# ============================================================================
# Planner Class
# ============================================================================

class Planner:
    """Method 图规划器"""

    def __init__(self, config: NanoBananaConfig):
        self.config = config
        self.api_key = config.api.api_key
        self.base_url = config.api.base_url
        self.model = config.api.plan_model
        self.timeout = config.generation.timeout

    def plan(self, input_text: str, source_file: Optional[str] = None) -> MethodPlan:
        """
        分析输入文档，生成 Method 图规划
        
        Args:
            input_text: 论文/研究想法文本
            source_file: 源文件路径（可选）
            
        Returns:
            MethodPlan 实例
        """
        console.print(f"\n[bold blue]{'='*60}[/bold blue]")
        console.print(f"[bold green][规划中][/bold green] 分析输入文档...")
        console.print(f"[dim][模型] {self.model}[/dim]")
        console.print(f"[dim][输入长度] {len(input_text)} 字符[/dim]")
        console.print(f"[bold blue]{'='*60}[/bold blue]")

        # 调用 API
        raw_json = self._call_planner_api(input_text)
        
        if raw_json is None:
            raise RuntimeError("规划 API 调用失败")

        # 解析并验证
        plan = self._parse_and_validate(raw_json)
        
        console.print(f"\n[bold green][✓ 规划完成][/bold green]")
        console.print(f"  论文: {plan.paper.title}")
        console.print(f"  图表数量: {len(plan.figures)}")
        for fig in plan.figures:
            console.print(f"    - {fig.figure_id}: {fig.category.value}")

        return plan

    def _call_planner_api(self, input_text: str) -> Optional[str]:
        """调用规划模型 API"""
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        user_prompt = f"""Please analyze the following research paper/idea and generate a method figure plan.

=== INPUT DOCUMENT ===
{input_text}
=== END OF DOCUMENT ===

Generate the JSON plan following the schema exactly. Output ONLY valid JSON."""

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": 8192,
            "temperature": 0.7,
        }

        try:
            response = requests.post(
                url, headers=headers, json=payload, timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()
                if "choices" in data and len(data["choices"]) > 0:
                    content = data["choices"][0].get("message", {}).get("content", "")
                    return self._extract_json(content)
                else:
                    console.print("[bold red][错误][/bold red] 响应格式异常")
                    return None
            else:
                console.print(
                    f"[bold red][错误][/bold red] API 返回 {response.status_code}: {response.text[:300]}"
                )
                return None

        except requests.exceptions.Timeout:
            console.print("[bold red][错误][/bold red] 请求超时")
            return None
        except Exception as e:
            console.print(f"[bold red][错误][/bold red] {str(e)}")
            return None

    def _extract_json(self, content: str) -> str:
        """从响应中提取 JSON（处理可能的 markdown 包裹）"""
        content = content.strip()
        
        # 移除 markdown 代码块
        if content.startswith("```"):
            # 找到第一个换行后的内容
            lines = content.split("\n")
            # 移除首尾的 ``` 行
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            content = "\n".join(lines)
        
        return content.strip()

    def _parse_and_validate(self, raw_json: str) -> MethodPlan:
        """解析并验证 JSON"""
        try:
            data = json.loads(raw_json)
        except json.JSONDecodeError as e:
            console.print(f"[bold red][错误][/bold red] JSON 解析失败: {e}")
            console.print(f"[dim]原始内容: {raw_json[:500]}...[/dim]")
            raise ValueError(f"JSON 解析失败: {e}")

        # 为每个 figure 生成 prompt_image（如果不存在）
        console.print("[dim]生成渲染器 prompts...[/dim]")
        builder = PromptBuilder()
        for fig in data.get("figures", []):
            if not fig.get("prompt_image"):
                fig["prompt_image"] = builder.build_from_spec(fig)
            if not fig.get("prompt_negative"):
                fig["prompt_negative"] = builder.get_negative_prompt()
            # 确保有必需的字段（向后兼容）
            if "style" not in fig:
                fig["style"] = {
                    "background": "pure white",
                    "look": "clean vector, thin consistent strokes, flat design",
                    "icons": "small scientific icons",
                    "palette": fig.get("color_palette", ["teal", "emerald", "sky blue", "coral"])
                }
            if "text_policy" not in fig:
                fig["text_policy"] = {
                    "language": "en",
                    "max_words_per_label": 6,
                    "no_rotation": True,
                    "no_wrap": True
                }

        # 使用 Pydantic 验证
        try:
            plan = MethodPlan(**data)
        except Exception as e:
            console.print(f"[bold red][错误][/bold red] 数据验证失败: {e}")
            raise ValueError(f"数据验证失败: {e}")

        # 额外校验
        self._validate_plan(plan)

        return plan

    def _validate_plan(self, plan: MethodPlan):
        """额外校验规划"""
        errors = []

        # 检查图表数量
        if len(plan.figures) < 4:
            errors.append(f"图表数量不足: {len(plan.figures)} < 4")

        # 检查必需类别
        required_categories = {
            FigureCategory.OVERALL_PIPELINE,
            FigureCategory.ARCHITECTURE_DETAIL,
            FigureCategory.ALGORITHM_PSEUDOCODE,
            FigureCategory.DATA_PROCESSING,
        }
        present_categories = {fig.category for fig in plan.figures}
        missing = required_categories - present_categories
        if missing:
            errors.append(f"缺少必需类别: {[c.value for c in missing]}")

        # 检查每张图都有 prompt_image
        for fig in plan.figures:
            if not fig.prompt_image or len(fig.prompt_image.strip()) < 20:
                errors.append(f"{fig.figure_id}: prompt_image 为空或过短")

        if errors:
            for err in errors:
                console.print(f"[bold yellow][警告][/bold yellow] {err}")
            # 不抛出异常，只警告


def validate_plan_json(json_str: str) -> tuple[bool, list[str]]:
    """
    校验规划 JSON 的独立函数（用于测试）
    
    Returns:
        (is_valid, error_messages)
    """
    errors = []
    
    # 1. JSON 可解析
    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as e:
        return False, [f"JSON 解析失败: {e}"]

    # 2. 基本结构
    if "paper" not in data:
        errors.append("缺少 'paper' 字段")
    if "figures" not in data:
        errors.append("缺少 'figures' 字段")
        return False, errors

    figures = data.get("figures", [])
    
    # 3. 图表数量 >= 4
    if len(figures) < 4:
        errors.append(f"图表数量不足: {len(figures)} < 4")

    # 4. 类别覆盖
    required_categories = {"overall_pipeline", "architecture_detail", "algorithm_pseudocode", "data_processing"}
    present_categories = {fig.get("category") for fig in figures if isinstance(fig, dict)}
    missing = required_categories - present_categories
    if missing:
        errors.append(f"缺少必需类别: {list(missing)}")

    # 5. 每张图都有 prompt_image
    for i, fig in enumerate(figures):
        if not isinstance(fig, dict):
            errors.append(f"figures[{i}] 不是对象")
            continue
        prompt = fig.get("prompt_image", "")
        if not prompt or len(str(prompt).strip()) < 20:
            fig_id = fig.get("figure_id", f"figures[{i}]")
            errors.append(f"{fig_id}: prompt_image 为空或过短")

    return len(errors) == 0, errors


def enhance_plan_prompts(plan_data: dict) -> dict:
    """
    增强规划中所有图表的 prompt_image，添加标准风格前缀

    Args:
        plan_data: 规划 JSON dict

    Returns:
        增强后的规划 dict
    """
    builder = PromptBuilder()

    for fig in plan_data.get("figures", []):
        original_prompt = fig.get("prompt_image", "")

        # 使用 prompt_builder 重新构建或增强
        if original_prompt:
            # 如果已有 prompt，增强它
            fig["prompt_image"] = enhance_existing_prompt(original_prompt)
        else:
            # 如果没有 prompt，从 spec 构建
            fig["prompt_image"] = builder.build_from_spec(fig)

        # 确保有负面提示词
        if not fig.get("prompt_negative"):
            fig["prompt_negative"] = builder.get_negative_prompt()

    return plan_data


def rebuild_prompts_from_spec(plan_data: dict) -> dict:
    """
    完全重建所有图表的 prompt_image（忽略原有 prompt）

    Args:
        plan_data: 规划 JSON dict

    Returns:
        重建后的规划 dict
    """
    builder = PromptBuilder()

    for fig in plan_data.get("figures", []):
        fig["prompt_image"] = builder.build_from_spec(fig)
        fig["prompt_negative"] = builder.get_negative_prompt()

    return plan_data


def process_plan_with_checks(plan_data: dict) -> dict:
    """
    完整处理规划：增强 prompts + 风险检查 + 尺寸优化

    Args:
        plan_data: 规划 JSON dict

    Returns:
        处理后的规划 dict
    """
    from .text_risk_checker import add_risk_flags_to_plan, update_sizes_in_plan

    # 1. 增强 prompts
    plan_data = enhance_plan_prompts(plan_data)

    # 2. 添加风险标记
    plan_data = add_risk_flags_to_plan(plan_data)

    # 3. 优化尺寸
    plan_data = update_sizes_in_plan(plan_data)

    return plan_data
