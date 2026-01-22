"""文字风险检查器 - 检测图表中可能的文字过多问题"""

from dataclasses import dataclass, field
from typing import List, Tuple

from ..schemas import FigureCategory


# ============================================================================
# 风险类型定义
# ============================================================================

class RiskFlag:
    """风险标记常量"""
    TEXT_OVERFLOW = "text_overflow"
    LONG_LABELS = "long_labels"
    DENSE_CONTENT = "dense_content"
    PSEUDOCODE_HEAVY = "pseudocode_heavy"
    FORMULA_HEAVY = "formula_heavy"
    CHINESE_DENSE = "chinese_dense"


# ============================================================================
# 缓解建议
# ============================================================================

MITIGATION_SUGGESTIONS = {
    RiskFlag.TEXT_OVERFLOW: (
        "use numbered labels (①②③) + detailed caption; "
        "avoid putting full text on figure; "
        "consider postprocess overlay text with Pillow"
    ),
    RiskFlag.LONG_LABELS: (
        "shorten labels to ≤6 chars; "
        "use abbreviations or symbols; "
        "move details to caption"
    ),
    RiskFlag.DENSE_CONTENT: (
        "split into multiple figures; "
        "use hierarchical layout; "
        "simplify to key components only"
    ),
    RiskFlag.PSEUDOCODE_HEAVY: (
        "convert pseudocode to flowchart with numbered steps; "
        "avoid screenshot-style code blocks; "
        "use icons instead of text where possible"
    ),
    RiskFlag.FORMULA_HEAVY: (
        "minimize formulas on figure; "
        "use simple symbols (→, +, ×); "
        "put full equations in caption or text"
    ),
    RiskFlag.CHINESE_DENSE: (
        "Chinese text is harder for AI to render clearly; "
        "use English labels + Chinese caption; "
        "or postprocess overlay Chinese text"
    ),
}


# ============================================================================
# 检查阈值
# ============================================================================

@dataclass
class RiskThresholds:
    """风险检查阈值"""
    max_must_include_items: int = 12
    max_label_length: int = 6
    max_caption_length: int = 100
    max_total_text_chars: int = 200
    chinese_char_ratio_threshold: float = 0.3


DEFAULT_THRESHOLDS = RiskThresholds()


# ============================================================================
# 检查结果
# ============================================================================

@dataclass
class RiskCheckResult:
    """风险检查结果"""
    risk_flags: List[str] = field(default_factory=list)
    mitigation: str = ""
    details: List[str] = field(default_factory=list)

    @property
    def has_risks(self) -> bool:
        return len(self.risk_flags) > 0

    def add_risk(self, flag: str, detail: str = ""):
        if flag not in self.risk_flags:
            self.risk_flags.append(flag)
        if detail:
            self.details.append(detail)

    def build_mitigation(self):
        """根据风险标记构建缓解建议"""
        suggestions = []
        for flag in self.risk_flags:
            if flag in MITIGATION_SUGGESTIONS:
                suggestions.append(MITIGATION_SUGGESTIONS[flag])
        self.mitigation = "; ".join(suggestions) if suggestions else ""


# ============================================================================
# 检查器
# ============================================================================

class TextRiskChecker:
    """文字风险检查器"""

    def __init__(self, thresholds: RiskThresholds = None):
        self.thresholds = thresholds or DEFAULT_THRESHOLDS

    def check_figure(self, fig_spec: dict) -> RiskCheckResult:
        """
        检查单张图表的文字风险
        
        Args:
            fig_spec: FigureSpec 的 dict 表示
            
        Returns:
            RiskCheckResult
        """
        result = RiskCheckResult()

        # 1. 检查 must_include 数量
        must_include = fig_spec.get("must_include", [])
        if len(must_include) > self.thresholds.max_must_include_items:
            result.add_risk(
                RiskFlag.TEXT_OVERFLOW,
                f"must_include has {len(must_include)} items (>{self.thresholds.max_must_include_items})"
            )

        # 2. 检查标签长度
        long_labels = [
            item for item in must_include
            if len(item) > self.thresholds.max_label_length
        ]
        if long_labels:
            result.add_risk(
                RiskFlag.LONG_LABELS,
                f"{len(long_labels)} labels exceed {self.thresholds.max_label_length} chars"
            )

        # 3. 检查 caption 长度
        caption_zh = fig_spec.get("caption_zh", "")
        caption_en = fig_spec.get("caption_en", "")
        if len(caption_zh) > self.thresholds.max_caption_length:
            result.add_risk(
                RiskFlag.DENSE_CONTENT,
                f"caption_zh is {len(caption_zh)} chars (>{self.thresholds.max_caption_length})"
            )

        # 4. 检查总文本量
        total_text = " ".join(must_include) + caption_zh + caption_en
        if len(total_text) > self.thresholds.max_total_text_chars:
            result.add_risk(
                RiskFlag.TEXT_OVERFLOW,
                f"total text is {len(total_text)} chars (>{self.thresholds.max_total_text_chars})"
            )

        # 5. 检查类别特定风险
        category = fig_spec.get("category", "")
        if category == FigureCategory.ALGORITHM_PSEUDOCODE.value:
            # 算法图更容易有文字问题
            if len(must_include) > 8:
                result.add_risk(
                    RiskFlag.PSEUDOCODE_HEAVY,
                    "algorithm figure with many text items"
                )

        if category == FigureCategory.LOSS_OBJECTIVE.value:
            # 损失函数图可能有公式
            goal = fig_spec.get("goal", "").lower()
            if any(kw in goal for kw in ["formula", "equation", "公式", "方程"]):
                result.add_risk(
                    RiskFlag.FORMULA_HEAVY,
                    "loss figure likely contains formulas"
                )

        # 6. 检查中文密度
        chinese_chars = sum(1 for c in total_text if "\u4e00" <= c <= "\u9fff")
        if total_text and chinese_chars / max(len(total_text), 1) > self.thresholds.chinese_char_ratio_threshold:
            if len(must_include) > 6:
                result.add_risk(
                    RiskFlag.CHINESE_DENSE,
                    f"high Chinese character ratio with {len(must_include)} labels"
                )

        # 构建缓解建议
        result.build_mitigation()

        return result

    def check_plan(self, plan_data: dict) -> dict:
        """
        检查整个规划的文字风险，并更新 figure specs
        
        Args:
            plan_data: MethodPlan 的 dict 表示
            
        Returns:
            更新后的 plan_data（添加了 risk_flags 和 mitigation）
        """
        for fig in plan_data.get("figures", []):
            result = self.check_figure(fig)
            if result.has_risks:
                fig["risk_flags"] = result.risk_flags
                fig["mitigation"] = result.mitigation

        return plan_data


# ============================================================================
# 便捷函数
# ============================================================================

def check_text_risks(fig_spec: dict) -> RiskCheckResult:
    """检查单张图表的文字风险"""
    checker = TextRiskChecker()
    return checker.check_figure(fig_spec)


def add_risk_flags_to_plan(plan_data: dict) -> dict:
    """为规划中的所有图表添加风险标记"""
    checker = TextRiskChecker()
    return checker.check_plan(plan_data)


def get_recommended_size(category: str) -> str:
    """
    根据图表类别推荐尺寸
    
    横向 pipeline 类型推荐 2560x1440
    其他类型推荐 2048x2048
    """
    horizontal_categories = {
        FigureCategory.OVERALL_PIPELINE.value,
        FigureCategory.DATA_PROCESSING.value,
    }
    
    if category in horizontal_categories:
        return "2560x1440"
    return "2048x2048"


def update_sizes_in_plan(plan_data: dict) -> dict:
    """根据类别更新规划中所有图表的尺寸"""
    for fig in plan_data.get("figures", []):
        category = fig.get("category", "")
        recommended = get_recommended_size(category)
        
        # 只在使用默认尺寸时更新
        current_size = fig.get("render", {}).get("size", "")
        if not current_size or current_size in ["1024x1024", "2048x2048"]:
            if "render" not in fig:
                fig["render"] = {}
            fig["render"]["size"] = recommended

    return plan_data
