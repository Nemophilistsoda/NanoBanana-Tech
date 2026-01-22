"""
Pydantic 数据模型 - 请求和响应结构定义
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime


# ============ 枚举定义 ============

class TaskStatus(str, Enum):
    """任务状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class FigureCategory(str, Enum):
    """传统图类别"""
    OVERALL_PIPELINE = "overall_pipeline"
    ARCHITECTURE_DETAIL = "architecture_detail"
    ALGORITHM_PSEUDOCODE = "algorithm_pseudocode"
    DATA_PROCESSING = "data_processing"


# ============ 上传相关 ============

class UploadResponse(BaseModel):
    """文档上传响应"""
    status: str = "success"
    document_id: str
    filename: str
    content_preview: str = Field(description="前500字符预览")
    word_count: int
    detected_language: str


# ============ 传统图相关 ============

class TraditionalPlanRequest(BaseModel):
    """传统图规划请求"""
    document_id: str
    categories: Optional[List[FigureCategory]] = None


class FigurePlanInfo(BaseModel):
    """图表规划信息"""
    figure_id: str
    category: str
    goal: str
    preview_prompt: str = Field(description="提示词预览（前200字）")


class TraditionalPlanResponse(BaseModel):
    """传统图规划响应"""
    status: str = "success"
    paper_title: str
    paper_summary: str
    figures: List[FigurePlanInfo]


class TraditionalGenerateRequest(BaseModel):
    """传统图生成请求"""
    document_id: str
    figure_ids: Optional[List[str]] = None


class GenerateResponse(BaseModel):
    """图生成响应"""
    status: str = "processing"
    task_id: str
    total_figures: int
    estimated_time: int = Field(description="预估秒数")


# ============ Methodology风格相关 ============

class MethodologyStyle(BaseModel):
    """Methodology风格信息"""
    id: str
    name_en: str
    name_zh: str
    description: str
    preview_image: Optional[str] = None
    best_for: List[str]


class MethodologyStylesResponse(BaseModel):
    """Methodology风格列表响应"""
    styles: List[MethodologyStyle]


class MethodologyGenerateRequest(BaseModel):
    """Methodology图生成请求"""
    document_id: str
    style_id: str
    custom_options: Optional[Dict[str, Any]] = None


# ============ 任务相关 ============

class TaskProgress(BaseModel):
    """任务进度"""
    current: int = 0
    total: int = 0
    current_figure: str = ""
    percent: float = 0.0


class FigureResult(BaseModel):
    """单张图结果"""
    figure_id: str
    filename: str
    url: str
    status: str
    error: Optional[str] = None


class TaskStatusResponse(BaseModel):
    """任务状态响应"""
    task_id: str
    status: TaskStatus
    progress: TaskProgress
    results: List[FigureResult] = []
    error: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None


# ============ 通用 ============

class ErrorResponse(BaseModel):
    """错误响应"""
    status: str = "error"
    message: str
    detail: Optional[str] = None
