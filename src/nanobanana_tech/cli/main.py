"""NanoBanana Tech CLI - 主入口"""

import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, List

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from ..core import (
    load_config,
    ensure_output_dir,
    ImageClient,
    Planner,
    validate_plan_json,
    enhance_plan_prompts,
    process_plan_with_checks,
    STYLE_PREFIX,
    NEGATIVE_PROMPT,
)
from ..schemas import Manifest, ManifestEntry

console = Console()


def slugify(text: str) -> str:
    """将文本转换为 URL 友好的 slug"""
    # 移除特殊字符，保留字母数字和中文
    text = re.sub(r'[^\w\s\u4e00-\u9fff-]', '', text)
    # 替换空格为下划线
    text = re.sub(r'\s+', '_', text)
    # 截断长度
    return text[:50].strip('_')


@click.group()
@click.version_option(version="0.1.0", prog_name="nbt")
def cli():
    """NanoBanana Tech - 论文 Method 图生成工具
    
    \b
    命令:
      plan    - 分析论文/想法，生成图表规划 JSON
      render  - 根据规划 JSON 批量生成图片
      prompt  - 直接输入提示词生成单张图片
    """
    pass


# ============================================================================
# plan 命令
# ============================================================================

@cli.command()
@click.option(
    "--input", "-i", "input_path",
    required=True,
    type=click.Path(exists=True),
    help="输入文件路径 (.md/.txt) 或直接文本"
)
@click.option(
    "--config", "-c", "config_path",
    default="config.json",
    type=click.Path(),
    help="配置文件路径 (默认: config.json)"
)
@click.option(
    "--out", "-o", "output_path",
    default="plan.json",
    type=click.Path(),
    help="输出规划 JSON 路径 (默认: plan.json)"
)
@click.option(
    "--validate-only", is_flag=True,
    help="仅验证现有规划文件，不调用 API"
)
def plan(input_path: str, config_path: str, output_path: str, validate_only: bool):
    """分析论文/研究想法，生成 Method 图规划 JSON
    
    \b
    示例:
      nbt plan --input paper.md --out plan.json
      nbt plan -i idea.txt -c config.json -o my_plan.json
      nbt plan --input plan.json --validate-only
    """
    console.print(Panel.fit(
        "[bold blue]NanoBanana Tech[/bold blue] - Method 图规划器",
        border_style="blue"
    ))

    # 验证模式
    if validate_only:
        _validate_plan_file(input_path)
        return

    # 加载配置
    try:
        config = load_config(config_path)
    except SystemExit:
        return

    # 读取输入
    input_file = Path(input_path)
    if not input_file.exists():
        console.print(f"[bold red][错误][/bold red] 输入文件不存在: {input_path}")
        sys.exit(1)

    with open(input_file, "r", encoding="utf-8") as f:
        input_text = f.read()

    console.print(f"[dim]输入文件: {input_path} ({len(input_text)} 字符)[/dim]")

    # 调用规划器
    planner = Planner(config)
    try:
        method_plan = planner.plan(input_text, source_file=str(input_file))
    except Exception as e:
        console.print(f"[bold red][错误][/bold red] 规划失败: {e}")
        sys.exit(1)

    # 保存输出
    output_file = Path(output_path)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(method_plan.model_dump(), f, ensure_ascii=False, indent=2)

    console.print(f"\n[bold green][✓ 保存成功][/bold green] {output_file}")

    # 显示摘要
    _show_plan_summary(method_plan.model_dump())


def _validate_plan_file(plan_path: str):
    """验证规划文件"""
    console.print(f"[dim]验证文件: {plan_path}[/dim]")
    
    try:
        with open(plan_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        console.print(f"[bold red][错误][/bold red] 无法读取文件: {e}")
        sys.exit(1)

    is_valid, errors = validate_plan_json(content)
    
    if is_valid:
        console.print("[bold green][✓ 验证通过][/bold green] 规划 JSON 有效")
        _show_plan_summary(json.loads(content))
    else:
        console.print("[bold red][✗ 验证失败][/bold red]")
        for err in errors:
            console.print(f"  • {err}")
        sys.exit(1)


def _show_plan_summary(plan_data: dict):
    """显示规划摘要"""
    table = Table(title="图表规划摘要", show_header=True)
    table.add_column("ID", style="cyan")
    table.add_column("类别", style="green")
    table.add_column("目标", style="white")
    table.add_column("Prompt 长度", style="yellow")

    for fig in plan_data.get("figures", []):
        table.add_row(
            fig.get("figure_id", "?"),
            fig.get("category", "?"),
            fig.get("goal", "?")[:40] + "...",
            str(len(fig.get("prompt_image", "")))
        )

    console.print(table)


# ============================================================================
# render 命令
# ============================================================================

@cli.command()
@click.option(
    "--plan", "-p", "plan_path",
    required=True,
    type=click.Path(exists=True),
    help="规划 JSON 文件路径"
)
@click.option(
    "--config", "-c", "config_path",
    default="config.json",
    type=click.Path(),
    help="配置文件路径 (默认: config.json)"
)
@click.option(
    "--output-dir", "-o", "output_dir",
    default="outputs",
    type=click.Path(),
    help="输出根目录 (默认: outputs)"
)
@click.option(
    "--only", "only_figures",
    default=None,
    help="只生成指定的图表，逗号分隔 (如 Fig1,Fig3)"
)
@click.option(
    "--overwrite", is_flag=True,
    help="覆盖已存在的图片"
)
def render(
    plan_path: str,
    config_path: str,
    output_dir: str,
    only_figures: Optional[str],
    overwrite: bool,
):
    """根据规划 JSON 批量生成图片
    
    \b
    输出目录结构:
      outputs/<paper_title_slug>/
        ├── plan.json
        ├── figures/
        │   ├── Fig1_overall_pipeline.png
        │   └── ...
        └── manifest.json
    
    \b
    示例:
      nbt render --plan plan.json
      nbt render -p plan.json -o ./my_outputs
      nbt render -p plan.json --only Fig1,Fig3
      nbt render -p plan.json --overwrite
    """
    console.print(Panel.fit(
        "[bold blue]NanoBanana Tech[/bold blue] - 图片渲染器",
        border_style="blue"
    ))

    # 加载配置
    try:
        config = load_config(config_path)
    except SystemExit:
        return

    # 读取规划
    with open(plan_path, "r", encoding="utf-8") as f:
        plan_data = json.load(f)

    # 完整处理：增强 prompts + 风险检查 + 尺寸优化
    plan_data = process_plan_with_checks(plan_data)

    # 获取论文标题并创建输出目录
    paper_title = plan_data.get("paper", {}).get("title", "untitled")
    paper_slug = slugify(paper_title)

    base_output_dir = Path(output_dir) / paper_slug
    figures_dir = base_output_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"[dim]输出目录: {base_output_dir}[/dim]")

    # 复制 plan.json 到输出目录
    plan_copy_path = base_output_dir / "plan.json"
    with open(plan_copy_path, "w", encoding="utf-8") as f:
        json.dump(plan_data, f, ensure_ascii=False, indent=2)

    # 过滤要生成的图表
    figures = plan_data.get("figures", [])
    if only_figures:
        only_set = set(only_figures.split(","))
        figures = [f for f in figures if f.get("figure_id") in only_set]
        if not figures:
            console.print(f"[bold red][错误][/bold red] 未找到指定的图表: {only_figures}")
            sys.exit(1)

    console.print(f"[dim]待生成图表: {len(figures)} 张[/dim]")

    # 显示风险警告
    _show_risk_warnings(figures)

    # 初始化客户端
    client = ImageClient(config, output_dir=figures_dir)

    # 初始化或加载 manifest
    manifest_path = base_output_dir / "manifest.json"
    if manifest_path.exists() and not overwrite:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = Manifest(**json.load(f))
    else:
        manifest = Manifest(paper_title=paper_title)

    # 批量生成
    results = []
    for i, fig in enumerate(figures, 1):
        fig_id = fig.get("figure_id", f"Fig{i}")
        category = fig.get("category", "unknown")
        filename = f"{fig_id}_{category}.png"
        
        # 检查是否已存在
        output_path = figures_dir / filename
        if output_path.exists() and not overwrite:
            existing_entry = manifest.get_entry(fig_id)
            if existing_entry and existing_entry.status == "success":
                console.print(f"[dim][跳过] {fig_id} 已存在[/dim]")
                results.append({"figure_id": fig_id, "success": True, "skipped": True})
                continue

        console.print(f"\n[bold][{i}/{len(figures)}][/bold] 生成 {fig_id}...")

        prompt = fig.get("prompt_image", "")
        negative_prompt = fig.get("prompt_negative", NEGATIVE_PROMPT)
        size = fig.get("render", {}).get("size", config.generation.default_size)

        # 创建或更新 manifest 条目
        entry = ManifestEntry(
            figure_id=fig_id,
            filename=filename,
            prompt=prompt[:500] + "..." if len(prompt) > 500 else prompt,
            prompt_negative=negative_prompt,
            model=config.api.image_model,
            size=size,
            status="pending",
        )
        
        # 移除旧条目（如果存在）
        manifest.entries = [e for e in manifest.entries if e.figure_id != fig_id]
        manifest.add_entry(entry)

        # 生成图片（带重试）
        result = client.generate(
            prompt=prompt,
            filename=filename,
            negative_prompt=negative_prompt,
            size=size,
            apply_style=False,  # prompt 已包含风格
            max_retries=2,
        )

        # 更新 manifest
        manifest.update_entry(
            figure_id=fig_id,
            status="success" if result.success else "failed",
            output_path=result.output_path,
            error=result.error,
            attempts=result.attempts,
        )

        results.append({
            "figure_id": fig_id,
            "success": result.success,
            "skipped": False,
            "path": result.output_path,
            "error": result.error,
        })

        # 每次生成后保存 manifest
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest.model_dump(), f, ensure_ascii=False, indent=2)

    # 显示结果摘要
    _show_render_summary(results, manifest)
    console.print(f"\n[dim]Manifest: {manifest_path}[/dim]")


def _show_risk_warnings(figures: list):
    """显示风险警告"""
    risky_figures = [f for f in figures if f.get("risk_flags")]

    if not risky_figures:
        return

    console.print("\n[bold yellow]⚠ 文字风险警告[/bold yellow]")
    console.print("[yellow]以下图表可能存在文字过多问题，建议关注生成质量：[/yellow]")

    for fig in risky_figures:
        fig_id = fig.get("figure_id", "?")
        flags = fig.get("risk_flags", [])
        mitigation = fig.get("mitigation", "")

        console.print(f"\n  [bold yellow]{fig_id}[/bold yellow]")
        console.print(f"    风险: [yellow]{', '.join(flags)}[/yellow]")
        if mitigation:
            console.print(f"    建议: [dim]{mitigation}[/dim]")

    console.print("")


def _show_render_summary(results: list, manifest: Manifest):
    """显示渲染结果摘要"""
    summary = manifest.summary()
    
    console.print(f"\n[bold]渲染完成[/bold]")
    console.print(f"  成功: {summary['success']}")
    console.print(f"  失败: {summary['failed']}")
    console.print(f"  跳过: {sum(1 for r in results if r.get('skipped'))}")
    
    # 显示失败的图表
    failed = [r for r in results if not r["success"] and not r.get("skipped")]
    if failed:
        console.print("\n[bold red]失败的图表:[/bold red]")
        for r in failed:
            console.print(f"  • {r['figure_id']}: {r.get('error', '未知错误')}")


# ============================================================================
# prompt 命令
# ============================================================================

@cli.command()
@click.option(
    "--text", "-t", "prompt_text",
    required=True,
    help="图片描述提示词"
)
@click.option(
    "--config", "-c", "config_path",
    default="config.json",
    type=click.Path(),
    help="配置文件路径 (默认: config.json)"
)
@click.option(
    "--size", "-s", "size",
    default="2048x2048",
    help="图片尺寸 (默认: 2048x2048)"
)
@click.option(
    "--output", "-o", "output_path",
    default=None,
    help="输出文件路径 (默认: outputs/custom/prompt_<timestamp>.png)"
)
@click.option(
    "--no-style", is_flag=True,
    help="不自动添加风格前缀"
)
def prompt(
    prompt_text: str,
    config_path: str,
    size: str,
    output_path: Optional[str],
    no_style: bool,
):
    """直接输入提示词生成单张图片
    
    \b
    自动添加 Nature 风格前缀和文字要求。
    输出到 outputs/custom/ 目录。
    
    \b
    示例:
      nbt prompt --text "A clean pipeline diagram showing data flow"
      nbt prompt -t "科学信息图" -s 2560x1440
      nbt prompt -t "..." -o my_figure.png
      nbt prompt -t "..." --no-style
    """
    console.print(Panel.fit(
        "[bold blue]NanoBanana Tech[/bold blue] - 单图生成",
        border_style="blue"
    ))

    # 加载配置
    try:
        config = load_config(config_path)
    except SystemExit:
        return

    # 确定输出目录和文件名
    if output_path:
        out_file = Path(output_path)
        out_dir = out_file.parent
        filename = out_file.name
    else:
        out_dir = Path("outputs") / "custom"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"prompt_{timestamp}.png"

    out_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"[dim]输出: {out_dir / filename}[/dim]")
    console.print(f"[dim]尺寸: {size}[/dim]")
    console.print(f"[dim]风格前缀: {'否' if no_style else '是'}[/dim]")

    # 初始化客户端
    client = ImageClient(config, output_dir=out_dir)

    # 生成图片
    result = client.generate(
        prompt=prompt_text,
        filename=filename,
        size=size,
        apply_style=not no_style,
        max_retries=2,
    )

    if result.success:
        console.print(f"\n[bold green][✓ 成功][/bold green] 图片已保存到: {result.output_path}")
    else:
        console.print(f"\n[bold red][✗ 失败][/bold red] {result.error}")
        sys.exit(1)


# ============================================================================
# 入口点
# ============================================================================

def main():
    """CLI 入口点"""
    cli()


if __name__ == "__main__":
    main()
