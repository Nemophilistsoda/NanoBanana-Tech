"""Method 图规划数据结构 - 完整 JSON Schema"""

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class FigureCategory(str, Enum):
    """图表类别"""
    OVERALL_PIPELINE = "overall_pipeline"
    ARCHITECTURE_DETAIL = "architecture_detail"
    ALGORITHM_PSEUDOCODE = "algorithm_pseudocode"
    DATA_PROCESSING = "data_processing"
    LOSS_OBJECTIVE = "loss_objective"


class PaperInfo(BaseModel):
    """论文基本信息"""
    title: str = Field(..., description="论文标题")
    one_sentence_summary: str = Field(..., description="一句话总结")
    method_keypoints: List[str] = Field(default_factory=list, description="方法要点")
    assumptions: List[str] = Field(default_factory=list, description="假设/前提")


class FigureStyle(BaseModel):
    """图表风格"""
    background: str = Field(default="pure white", description="背景")
    look: str = Field(
        default="clean vector, thin consistent strokes, flat design",
        description="整体风格"
    )
    icons: str = Field(
        default="small scientific icons, technical not decorative",
        description="图标风格"
    )
    palette: List[str] = Field(
        default_factory=lambda: ["teal", "emerald", "sky blue", "coral", "soft orange", "light purple"],
        description="调色板"
    )


class TextPolicy(BaseModel):
    """文字策略"""
    language: str = Field(default="zh", description="语言 zh|en")
    max_words_per_label: int = Field(default=6, description="每个标签最大词数")
    no_rotation: bool = Field(default=True, description="禁止旋转文字")
    no_wrap: bool = Field(default=True, description="禁止换行")


class RenderConfig(BaseModel):
    """渲染配置"""
    size: str = Field(default="2048x2048", description="图片尺寸")
    n_images: int = Field(default=1, description="生成数量")


class RiskInfo(BaseModel):
    """风险信息"""
    risk_flags: List[str] = Field(default_factory=list, description="风险标记列表")
    mitigation: str = Field(default="", description="缓解建议")


class FigureSpec(BaseModel):
    """单张图表规格"""
    figure_id: str = Field(..., description="图表 ID，如 Fig1")
    category: FigureCategory = Field(..., description="图表类别")
    paper_anchor: str = Field(..., description="对应论文位置，如 Section 3.1")
    placement_suggestion: str = Field(..., description="放置建议")
    goal: str = Field(..., description="这张图要解释什么")
    must_include: List[str] = Field(default_factory=list, description="必须包含的元素")
    avoid: List[str] = Field(default_factory=list, description="避免出现的内容")
    caption_zh: str = Field(..., description="中文图注")
    caption_en: str = Field(..., description="英文图注")
    style: FigureStyle = Field(default_factory=FigureStyle)
    text_policy: TextPolicy = Field(default_factory=TextPolicy)
    prompt_image: str = Field(..., description="给 Nano Banana Pro 的最终提示词")
    prompt_negative: str = Field(default="", description="负面提示词")
    render: RenderConfig = Field(default_factory=RenderConfig)
    # 风险检查字段
    risk_flags: List[str] = Field(default_factory=list, description="风险标记")
    mitigation: str = Field(default="", description="缓解建议")

    @field_validator("prompt_image")
    @classmethod
    def validate_prompt_not_empty(cls, v: str) -> str:
        if not v or len(v.strip()) < 20:
            raise ValueError("prompt_image 必须非空且长度>=20")
        return v


class MethodPlan(BaseModel):
    """完整的 Method 图规划"""
    paper: PaperInfo = Field(..., description="论文信息")
    figures: List[FigureSpec] = Field(default_factory=list, description="图表列表")

    def get_by_category(self, category: FigureCategory) -> List[FigureSpec]:
        """按类别获取图表"""
        return [f for f in self.figures if f.category == category]


class ManifestEntry(BaseModel):
    """Manifest 记录条目 - 完整版"""
    figure_id: str = Field(..., description="图表 ID")
    filename: str = Field(..., description="输出文件名")
    prompt: str = Field(..., description="使用的提示词")
    prompt_negative: str = Field(default="", description="负面提示词")
    model: str = Field(..., description="使用的模型")
    size: str = Field(default="2048x2048", description="图片尺寸")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    output_path: Optional[str] = Field(None, description="输出文件路径")
    status: str = Field(default="pending")  # pending, success, failed
    error: Optional[str] = Field(None, description="错误信息")
    attempts: int = Field(default=1, description="尝试次数")


class Manifest(BaseModel):
    """生成记录 Manifest"""
    paper_title: str = Field(default="", description="论文标题")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    entries: List[ManifestEntry] = Field(default_factory=list)

    def add_entry(self, entry: ManifestEntry):
        self.entries.append(entry)
        self.updated_at = datetime.now().isoformat()

    def update_entry(
        self,
        figure_id: str,
        status: str,
        output_path: Optional[str] = None,
        error: Optional[str] = None,
        attempts: int = 1,
    ):
        """更新条目状态"""
        for entry in self.entries:
            if entry.figure_id == figure_id:
                entry.status = status
                entry.output_path = output_path
                entry.error = error
                entry.attempts = attempts
                entry.timestamp = datetime.now().isoformat()
                break
        self.updated_at = datetime.now().isoformat()

    def get_entry(self, figure_id: str) -> Optional[ManifestEntry]:
        """获取指定条目"""
        for entry in self.entries:
            if entry.figure_id == figure_id:
                return entry
        return None

    def get_pending(self) -> List[ManifestEntry]:
        """获取待处理条目"""
        return [e for e in self.entries if e.status == "pending"]

    def get_failed(self) -> List[ManifestEntry]:
        """获取失败条目"""
        return [e for e in self.entries if e.status == "failed"]

    def summary(self) -> dict:
        """获取摘要统计"""
        return {
            "total": len(self.entries),
            "success": sum(1 for e in self.entries if e.status == "success"),
            "failed": sum(1 for e in self.entries if e.status == "failed"),
            "pending": sum(1 for e in self.entries if e.status == "pending"),
        }
