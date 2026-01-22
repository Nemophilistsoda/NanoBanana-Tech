"""
传统4种图生成API路由
"""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from typing import Optional, List

from web.api.deps import get_document_service, get_task_manager, get_config
from web.models.schemas import (
    TraditionalPlanRequest,
    TraditionalPlanResponse,
    TraditionalGenerateRequest,
    GenerateResponse,
    FigurePlanInfo,
    ErrorResponse,
)

router = APIRouter(prefix="/traditional")


@router.post(
    "/plan",
    response_model=TraditionalPlanResponse,
    responses={400: {"model": ErrorResponse}},
    summary="生成传统图规划",
    description="分析文档内容，生成传统4种图（overall_pipeline, architecture_detail, algorithm_pseudocode, data_processing）的规划",
)
async def create_plan(
    request: TraditionalPlanRequest,
    doc_service=Depends(get_document_service),
    config=Depends(get_config),
):
    """
    生成传统Method图规划

    - **document_id**: 上传文档返回的ID
    - **categories**: 可选，指定要生成的图表类别，默认全部4种
    """
    try:
        # 导入核心模块
        from nanobanana_tech.core import Planner
        from nanobanana_tech.core.planner import process_plan_with_checks

        # 获取文档内容
        content = doc_service.get_content(request.document_id)

        # 调用规划器
        planner = Planner(config)
        plan = planner.plan(content)
        plan_data = plan.model_dump()

        # 处理规划（添加风险检查、尺寸优化等）
        plan_data = process_plan_with_checks(plan_data)

        # 过滤类别
        figures = plan_data.get("figures", [])
        if request.categories:
            category_values = [c.value for c in request.categories]
            figures = [f for f in figures if f["category"] in category_values]

        # 构建响应
        figure_infos = []
        for fig in figures:
            prompt_preview = fig.get("prompt_image", "")[:200]
            if len(fig.get("prompt_image", "")) > 200:
                prompt_preview += "..."

            figure_infos.append(FigurePlanInfo(
                figure_id=fig["figure_id"],
                category=fig["category"],
                goal=fig.get("goal", ""),
                preview_prompt=prompt_preview,
            ))

        paper_info = plan_data.get("paper", {})

        return TraditionalPlanResponse(
            status="success",
            paper_title=paper_info.get("title", "Untitled"),
            paper_summary=paper_info.get("one_sentence_summary", ""),
            figures=figure_infos,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"规划生成失败: {str(e)}")


@router.post(
    "/generate",
    response_model=GenerateResponse,
    responses={400: {"model": ErrorResponse}},
    summary="执行传统图生成",
    description="根据规划执行图片生成（后台异步任务）",
)
async def generate_figures(
    request: TraditionalGenerateRequest,
    background_tasks: BackgroundTasks,
    doc_service=Depends(get_document_service),
    task_manager=Depends(get_task_manager),
    config=Depends(get_config),
):
    """
    执行传统图生成（后台任务）

    - **document_id**: 上传文档返回的ID
    - **figure_ids**: 可选，指定要生成的图表ID，默认全部
    """
    try:
        # 验证文档存在
        doc_info = doc_service.get_document(request.document_id)
        if doc_info is None:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 先生成规划以确定图表数量
        from nanobanana_tech.core import Planner
        from nanobanana_tech.core.planner import process_plan_with_checks

        planner = Planner(config)
        plan = planner.plan(doc_info.content)
        plan_data = process_plan_with_checks(plan.model_dump())

        figures = plan_data.get("figures", [])
        if request.figure_ids:
            figures = [f for f in figures if f["figure_id"] in request.figure_ids]

        # 创建任务
        task_id = task_manager.create_task(
            task_type="traditional",
            document_id=request.document_id,
            figure_ids=request.figure_ids,
            plan_data=plan_data,
        )

        # 添加后台任务
        background_tasks.add_task(
            task_manager.run_traditional_generation,
            task_id
        )

        return GenerateResponse(
            status="processing",
            task_id=task_id,
            total_figures=len(figures),
            estimated_time=len(figures) * 30,  # 预估每张图30秒
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"任务创建失败: {str(e)}")
