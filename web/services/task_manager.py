"""
任务管理器 - 管理异步图片生成任务
"""

import asyncio
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, List
from dataclasses import dataclass, field
from enum import Enum
import sys
import traceback


class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class TaskProgress:
    current: int = 0
    total: int = 0
    current_figure: str = ""
    percent: float = 0.0


@dataclass
class FigureResult:
    figure_id: str
    filename: str
    status: str  # success | failed
    path: Optional[str] = None
    error: Optional[str] = None


@dataclass
class Task:
    task_id: str
    task_type: str  # "traditional" | "methodology"
    document_id: str
    status: TaskStatus = TaskStatus.PENDING
    progress: TaskProgress = field(default_factory=TaskProgress)
    results: List[FigureResult] = field(default_factory=list)
    error: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None

    # 任务参数
    style_id: Optional[str] = None  # for methodology
    figure_ids: Optional[List[str]] = None  # for traditional
    plan_data: Optional[dict] = None  # 缓存的规划数据


class TaskManager:
    """异步任务管理器"""

    def __init__(self, config, doc_service, output_dir: Path):
        self.config = config
        self.doc_service = doc_service
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.tasks: Dict[str, Task] = {}

    def create_task(
        self,
        task_type: str,
        document_id: str,
        style_id: Optional[str] = None,
        figure_ids: Optional[List[str]] = None,
        plan_data: Optional[dict] = None,
    ) -> str:
        """创建新任务"""
        task_id = str(uuid.uuid4())
        task = Task(
            task_id=task_id,
            task_type=task_type,
            document_id=document_id,
            style_id=style_id,
            figure_ids=figure_ids,
            plan_data=plan_data,
        )
        self.tasks[task_id] = task
        return task_id

    def get_task(self, task_id: str) -> Optional[Task]:
        """获取任务状态"""
        return self.tasks.get(task_id)

    def get_task_output_dir(self, task_id: str) -> Path:
        """获取任务输出目录"""
        task_dir = self.output_dir / task_id
        task_dir.mkdir(parents=True, exist_ok=True)
        return task_dir

    async def run_traditional_generation(self, task_id: str):
        """执行传统图生成"""
        task = self.tasks.get(task_id)
        if not task:
            return

        task.status = TaskStatus.PROCESSING

        try:
            # 导入核心模块
            from nanobanana_tech.core import Planner, ImageClient
            from nanobanana_tech.core.planner import process_plan_with_checks

            # 获取文档内容
            content = self.doc_service.get_content(task.document_id)

            # 如果没有规划数据，先生成规划
            if task.plan_data is None:
                planner = Planner(self.config)
                plan = planner.plan(content)
                task.plan_data = plan.model_dump()

            # 处理规划数据
            plan_data = process_plan_with_checks(task.plan_data)
            figures = plan_data.get("figures", [])

            # 如果指定了figure_ids，过滤
            if task.figure_ids:
                figures = [f for f in figures if f["figure_id"] in task.figure_ids]

            task.progress.total = len(figures)
            output_dir = self.get_task_output_dir(task_id)

            # 创建图像客户端
            client = ImageClient(self.config, output_dir=str(output_dir))

            # 逐个生成图片
            for i, fig in enumerate(figures):
                task.progress.current = i + 1
                task.progress.current_figure = f"{fig['figure_id']}_{fig['category']}"
                task.progress.percent = (i + 1) / len(figures) * 100

                filename = f"{fig['figure_id']}_{fig['category']}.png"

                try:
                    result = client.generate(
                        prompt=fig.get("prompt_image", ""),
                        filename=filename,
                        negative_prompt=fig.get("prompt_negative", ""),
                        size=fig.get("render", {}).get("size", "2048x2048"),
                    )

                    task.results.append(FigureResult(
                        figure_id=fig["figure_id"],
                        filename=filename,
                        status="success" if result.success else "failed",
                        path=result.output_path,
                        error=result.error,
                    ))
                except Exception as e:
                    task.results.append(FigureResult(
                        figure_id=fig["figure_id"],
                        filename=filename,
                        status="failed",
                        error=str(e),
                    ))

            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now().isoformat()

        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            traceback.print_exc()

    async def run_methodology_generation(self, task_id: str):
        """执行Methodology图生成"""
        task = self.tasks.get(task_id)
        if not task:
            return

        task.status = TaskStatus.PROCESSING
        task.progress.total = 1

        try:
            # 导入核心模块
            from nanobanana_tech.core import ImageClient
            from nanobanana_tech.core.methodology_prompts import MethodologyPromptService

            # 获取文档内容
            content = self.doc_service.get_content(task.document_id)

            # 构建提示词
            prompt = MethodologyPromptService.build_prompt(task.style_id, content)
            style = MethodologyPromptService.get_style(task.style_id)

            task.progress.current_figure = f"methodology_{task.style_id}"

            output_dir = self.get_task_output_dir(task_id)
            filename = f"methodology_{task.style_id}.png"

            # 创建图像客户端并生成
            client = ImageClient(self.config, output_dir=str(output_dir))
            result = client.generate(
                prompt=prompt,
                filename=filename,
                negative_prompt="",
                size=style.recommended_size,
            )

            task.progress.current = 1
            task.progress.percent = 100

            task.results.append(FigureResult(
                figure_id=f"methodology_{task.style_id}",
                filename=filename,
                status="success" if result.success else "failed",
                path=result.output_path,
                error=result.error,
            ))

            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now().isoformat()

        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            traceback.print_exc()
