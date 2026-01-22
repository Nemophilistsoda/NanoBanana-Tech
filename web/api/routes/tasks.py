"""
任务状态查询API路由
"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path

from web.api.deps import get_task_manager
from web.models.schemas import TaskStatusResponse, TaskProgress, FigureResult, TaskStatus

router = APIRouter(prefix="/tasks")


@router.get(
    "/{task_id}",
    response_model=TaskStatusResponse,
    summary="查询任务状态",
    description="查询图片生成任务的当前状态和进度",
)
async def get_task_status(
    task_id: str,
    task_manager=Depends(get_task_manager),
):
    """
    查询任务状态

    - **task_id**: 生成任务返回的任务ID
    """
    task = task_manager.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")

    # 转换结果格式
    results = []
    for r in task.results:
        results.append(FigureResult(
            figure_id=r.figure_id,
            filename=r.filename,
            url=f"/api/tasks/{task_id}/result/{r.figure_id}",
            status=r.status,
            error=r.error,
        ))

    return TaskStatusResponse(
        task_id=task.task_id,
        status=TaskStatus(task.status.value),
        progress=TaskProgress(
            current=task.progress.current,
            total=task.progress.total,
            current_figure=task.progress.current_figure,
            percent=task.progress.percent,
        ),
        results=results,
        error=task.error,
        created_at=task.created_at,
        completed_at=task.completed_at,
    )


@router.get(
    "/{task_id}/result/{figure_id}",
    summary="获取生成的图片",
    description="下载指定任务中生成的图片",
)
async def get_task_result(
    task_id: str,
    figure_id: str,
    task_manager=Depends(get_task_manager),
):
    """
    获取生成的图片文件

    - **task_id**: 任务ID
    - **figure_id**: 图片ID
    """
    task = task_manager.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")

    # 查找对应的结果
    result = next((r for r in task.results if r.figure_id == figure_id), None)
    if result is None:
        raise HTTPException(status_code=404, detail="图片不存在")

    if result.path is None or not Path(result.path).exists():
        raise HTTPException(status_code=404, detail="图片文件不存在")

    return FileResponse(
        result.path,
        media_type="image/png",
        filename=result.filename,
    )


@router.get(
    "/{task_id}/results",
    summary="获取所有生成结果",
    description="列出任务中所有生成的图片信息",
)
async def list_task_results(
    task_id: str,
    task_manager=Depends(get_task_manager),
):
    """
    列出任务中所有生成的图片
    """
    task = task_manager.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")

    results = []
    for r in task.results:
        results.append({
            "figure_id": r.figure_id,
            "filename": r.filename,
            "url": f"/api/tasks/{task_id}/result/{r.figure_id}",
            "status": r.status,
            "error": r.error,
        })

    return {
        "task_id": task_id,
        "status": task.status.value,
        "results": results,
    }
