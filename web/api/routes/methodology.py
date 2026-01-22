"""
Methodology风格API路由
"""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from typing import Optional

from web.api.deps import get_document_service, get_task_manager
from web.models.schemas import (
    MethodologyStylesResponse,
    MethodologyStyle as MethodologyStyleSchema,
    MethodologyGenerateRequest,
    GenerateResponse,
    ErrorResponse,
)

router = APIRouter(prefix="/methodology")


@router.get(
    "/styles",
    response_model=MethodologyStylesResponse,
    summary="获取Methodology风格列表",
    description="获取所有可用的7种Methodology图风格",
)
async def get_methodology_styles():
    """
    获取所有可用的Methodology风格

    返回7种风格的详细信息，包括：
    - 风格ID、中英文名称
    - 描述和适用场景
    - 预览图（如有）
    """
    from nanobanana_tech.core.methodology_prompts import MethodologyPromptService

    styles = MethodologyPromptService.get_all_styles()

    style_list = []
    for s in styles:
        style_list.append(MethodologyStyleSchema(
            id=s.id,
            name_en=s.name_en,
            name_zh=s.name_zh,
            description=s.description,
            preview_image=f"/static/assets/previews/{s.id}.png",
            best_for=s.best_for,
        ))

    return MethodologyStylesResponse(styles=style_list)


@router.get(
    "/styles/{style_id}",
    summary="获取单个风格详情",
)
async def get_style_detail(style_id: str):
    """获取指定风格的详细信息"""
    from nanobanana_tech.core.methodology_prompts import MethodologyPromptService

    try:
        info = MethodologyPromptService.get_style_info(style_id)
        return info
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post(
    "/generate",
    response_model=GenerateResponse,
    responses={400: {"model": ErrorResponse}},
    summary="生成Methodology图",
    description="使用指定风格生成Methodology图（后台异步任务）",
)
async def generate_methodology(
    request: MethodologyGenerateRequest,
    background_tasks: BackgroundTasks,
    doc_service=Depends(get_document_service),
    task_manager=Depends(get_task_manager),
):
    """
    生成Methodology风格图

    - **document_id**: 上传文档返回的ID
    - **style_id**: 选择的风格ID（7种之一）
    - **custom_options**: 可选自定义选项（颜色、尺寸等）
    """
    from nanobanana_tech.core.methodology_prompts import MethodologyPromptService

    try:
        # 验证文档存在
        doc_info = doc_service.get_document(request.document_id)
        if doc_info is None:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 验证风格存在
        try:
            style = MethodologyPromptService.get_style(request.style_id)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        # 创建任务
        task_id = task_manager.create_task(
            task_type="methodology",
            document_id=request.document_id,
            style_id=request.style_id,
        )

        # 添加后台任务
        background_tasks.add_task(
            task_manager.run_methodology_generation,
            task_id
        )

        return GenerateResponse(
            status="processing",
            task_id=task_id,
            total_figures=1,
            estimated_time=60,  # 预估60秒
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"任务创建失败: {str(e)}")


@router.post(
    "/preview-prompt",
    summary="预览生成的提示词",
    description="预览将用于生成的完整提示词（不实际生成图片）",
)
async def preview_prompt(
    request: MethodologyGenerateRequest,
    doc_service=Depends(get_document_service),
):
    """
    预览将用于生成的提示词

    用于调试和了解提示词内容
    """
    from nanobanana_tech.core.methodology_prompts import MethodologyPromptService

    try:
        # 验证文档存在
        doc_info = doc_service.get_document(request.document_id)
        if doc_info is None:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 构建提示词
        prompt = MethodologyPromptService.build_prompt(
            request.style_id,
            doc_info.content,
            request.custom_options,
        )

        style = MethodologyPromptService.get_style(request.style_id)

        return {
            "style_id": request.style_id,
            "style_name": style.name_zh,
            "recommended_size": style.recommended_size,
            "prompt_preview": prompt[:1000] + ("..." if len(prompt) > 1000 else ""),
            "prompt_length": len(prompt),
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
